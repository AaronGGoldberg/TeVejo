(() => {
  const database = new Promise((resolve, reject) => {
    const request = indexedDB.open("TeVejo-Pages", 1);
    request.onupgradeneeded = () => request.result.createObjectStore("demo");
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
  async function storage(value) {
    const db = await database;
    return new Promise((resolve, reject) => {
      const tx = db.transaction(
        "demo",
        value === undefined ? "readonly" : "readwrite",
      );
      const store = tx.objectStore("demo");
      const req =
        value === undefined
          ? store.get("v1")
          : value === null
            ? store.clear()
            : store.put(value, "v1");
      tx.oncomplete = () => resolve(req.result);
      tx.onabort = () => reject(tx.error);
    });
  }
  const ready = storage().then(async (saved) => {
    if (saved) return saved;
    const res = await fetch(new URL("demo.json", document.baseURI));
    if (!res.ok) throw Error("Não foi possível carregar os exemplos.");
    const data = await res.json();
    data.users.push({
      id: 99999,
      nome: "Administração local",
      username: "admin.demo",
      email: "admin@example.invalid",
      is_admin: true,
      is_convivente: true,
    });
    return data;
  });
  const by = (items, id) => items.find((x) => x.id === Number(id));
  const stamp = () => new Date().toISOString();
  const change = (arr, id, add) => {
    if (add && !arr.includes(id)) arr.push(id);
    if (!add && arr.includes(id)) arr.splice(arr.indexOf(id), 1);
  };
  function check(
    ok,
    msg = "Ação indisponível para este perfil de demonstração.",
  ) {
    if (!ok) throw Error(msg);
  }
  const session = (u) => ({
    access: "demo-" + u.id,
    refresh: "local",
    usuario: u,
  });
  const current = (d) =>
    d.users.find((x) => x.username === localStorage.getItem("tvpages_user"));
  function switchTo(user) {
    for (const [key, val] of Object.entries({
      user: user?.username,
      token: user && session(user).access,
      refresh: user && "local",
    })) {
      if (val) localStorage.setItem("tvpages_" + key, val);
      else localStorage.removeItem("tvpages_" + key);
    }
    location.replace(document.baseURI + "#/");
    location.reload();
  }
  async function formData(body) {
    if (!(body instanceof FormData)) return { ...body };
    const b = {};
    for (const [key, v] of body) {
      if (key === "tipos_ids") {
        (b.tipos_ids ??= []).push(Number(v));
        continue;
      }
      if (typeof v === "string") {
        b[key] = v;
        continue;
      }
      check(
        /^image\/(png|jpeg|webp|gif)$/.test(v.type) && v.size <= 5242880,
        "Use uma imagem de até 5 MB.",
      );
      b[key] = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(v);
      });
    }
    return b;
  }
  let queue = Promise.resolve();
  window.demoRequest = (method, url, body) => {
    const next = queue.then(async () => {
      const data = await ready;
      // Fora do IndexedDB para funcionar também em perfis salvos antes desta versão.
      if (new URL(url, location.origin).pathname === "/api/sobre-nos/bastidores/") {
        check(method === "GET" && current(data), "Escolha um perfil para abrir os bastidores.");
        const res = await fetch(new URL("bastidores.json", document.baseURI));
        check(res.ok, "Não foi possível carregar a história do TeVejo.");
        return res.json();
      }
      const write = method !== "GET";
      const draft = write ? structuredClone(data) : data;
      const result = route(
        draft,
        method,
        new URL(url, location.origin),
        await formData(body),
      );
      if (write) {
        await storage(draft);
        Object.assign(data, draft);
      }
      return structuredClone(result);
    });
    queue = next.catch(() => {});
    return next;
  };
  function route(d, method, url, b) {
    const [area, key, action, target, sub, cid, last] = url.pathname
      .slice(5)
      .replace(/\/$/, "")
      .split("/");
    const query = url.searchParams;
    const read = method === "GET",
      del = method === "DELETE",
      create = method === "POST";
    const me = current(d),
      uid = me?.id;
    const user = (id) => by(d.users, id);
    const newItem = () => ({ id: ++d.serial, criado_em: stamp() });
    const matches = (text, q) =>
      text.toLowerCase().includes((q || "").toLowerCase());
    const admin = (u) =>
      (u.administracao ??= {
        situacao: "ativa",
        sancao_ativa_id: null,
        sancoes: [],
        denuncias: [],
      });
    delete b.password;
    delete b.password_confirmacao;
    if (area === "usuarios" && key === "logout") return null;
    if (area === "usuarios" && key === "login") {
      const u = d.users.find(
        (x) => x.username === b.username || x.email === b.email,
      );
      check(u && !action, "Escolha um perfil fictício pelo botão Demo.");
      return session(u);
    }
    if (area === "usuarios" && key === "cadastro") {
      check(
        !d.users.some((x) => x.username === b.username),
        "Esse nome de usuário já existe.",
      );
      const u = {
        ...newItem(),
        username: b.username,
        nome: b.nome,
        email: b.username + "@example.invalid",
        is_convivente: true,
        is_curador: false,
        precisa_aceitar_termo: true,
      };
      d.users.push(u);
      return session(u);
    }
    if (!read) check(me);
    const groupView = (g) => ({
      ...g,
      moderador: user(g.owner)?.nome,
      co_moderadores: g.mods.map(user).filter(Boolean),
      is_membro: g.members.includes(uid),
      is_moderador: g.owner === uid || g.mods.includes(uid),
      membros_count: g.members.length,
      fui_banido: g.banned?.includes(uid) || false,
      minha_restricao: restriction(g, uid),
    });
    function restriction(g, id) {
      return (
        g.history?.find(
          (x) =>
            x.convivente_id === id &&
            x.tipo === "restringir" &&
            Date.parse(x.expira_em) > Date.now(),
        ) || null
      );
    }
    if (area === "usuarios") {
      check(me);
      if (key === "me") {
        if (action === "aceitar-termo") me.precisa_aceitar_termo = false;
        else if (action === "excluir") {
          check(
            uid > 100000,
            "Somente contas criadas localmente podem ser excluídas.",
          );
          d.users = d.users.filter((x) => x !== me);
          return null;
        } else if (!read) {
          for (const k of ["nome", "username", "biografia", "foto"])
            if (k in b) me[k] = b[k];
          if (b.remover_foto) me.foto = null;
        }
        return me;
      }
      if (key === "sancoes") {
        check(me.is_admin);
        const u = d.users.find((x) => by(admin(x).sancoes, action));
        Object.assign(by(admin(u).sancoes, action), {
          ativa: false,
          revogada_em: stamp(),
          revogada_por: me.nome,
          motivo_revogacao: b.motivo,
        });
        return Object.assign(admin(u), {
          situacao: "ativa",
          sancao_ativa_id: null,
        });
      }
      if (!action) {
        let list = d.users
          .filter((u) =>
            matches(u.nome + " " + u.username, query.get("search")),
          )
          .map((u) => ({
            ...u,
            situacao: admin(u).situacao,
            denuncias_pendentes: admin(u).denuncias.filter(
              (x) => x.status === "pendente",
            ).length,
          }));
        if (query.has("denunciadas"))
          list = list.filter((x) => x.denuncias_pendentes);
        const start = (Number(query.get("page") || 1) - 1) * 20;
        return {
          results: list.slice(start, start + 20),
          count: list.length,
          next: start + 20 < list.length ? "next" : null,
          previous: start ? "prev" : null,
        };
      }
      const u = user(action);
      check(u);
      if (target === "denunciar") {
        admin(u).denuncias.push({
          ...newItem(),
          ...b,
          denunciante: me.nome,
          status: "pendente",
        });
        return { mensagem: "Denúncia simulada." };
      }
      if (target === "sancoes") {
        check(me.is_admin);
        const s = {
          ...newItem(),
          ...b,
          ativa: true,
          aplicada_por: me.nome,
          criada_em: stamp(),
          expira_em: b.duracao_dias
            ? new Date(Date.now() + 86400000 * b.duracao_dias).toISOString()
            : null,
        };
        admin(u).sancoes.unshift(s);
        return Object.assign(admin(u), {
          situacao: b.tipo === "banir" ? "banida" : "restrita",
          sancao_ativa_id: s.id,
        });
      }
      return {
        ...u,
        administracao: me.is_admin ? admin(u) : undefined,
        comunidades: d.groups.filter((g) => g.members.includes(u.id)),
        postagens: d.groups.flatMap((g) =>
          g.posts
            .filter((p) => p.autor_id === u.id)
            .map((p) => ({
              ...p,
              comunidade: g.nome,
              comunidade_id: g.id,
              curtidas: p.curtidas_count,
              comentarios: p.comentarios_count,
            })),
        ),
      };
    }
    if (area === "conteudos" && key === "tags") {
      if (read) return d.tags;
      const tag = { ...newItem(), nome: b.nome };
      d.tags.push(tag);
      return tag;
    }
    if (area === "guias" || area === "conteudos") {
      const guide = area === "guias",
        list = guide ? d.guides : d.articles;
      const id = guide ? key : action,
        op = guide ? action : target;
      const view = (x) => ({
        ...x,
        favoritado_por_mim: x.saved?.includes(uid) || false,
        meu_progresso: x.progress?.[uid] || null,
        sou_autor: x.curador?.id === uid,
        pode_editar: !!me?.is_curador && x.curador?.id === uid,
        minha_denuncia: x.reports?.[uid] || null,
      });
      if (read && (!id || ["salvos", "favoritos"].includes(id)))
        return list
          .map(view)
          .filter(
            (x) =>
              (!guide || x.sou_autor || x.status === "publicado") &&
              (!id || x.favoritado_por_mim) &&
              (!query.has("meus") || x.sou_autor) &&
              (!query.has("caminho") || x.caminho === query.get("caminho")) &&
              matches(x.titulo + " " + x.resumo, query.get("busca")),
          );
      let x = by(list, id);
      if (!id && create) {
        check(me.is_curador);
        x = {
          ...newItem(),
          curador: { id: uid, nome: me.nome },
          status: "rascunho",
          passos: [],
          tipos: [],
        };
        list.unshift(x);
      }
      check(x);
      if (op === "favorito") {
        if (!read) change((x.saved ??= []), uid, !del);
        return { salvo: view(x).favoritado_por_mim };
      }
      if (op === "progresso") return ((x.progress ??= {})[uid] = b);
      if (op === "denunciar")
        return ((x.reports ??= {})[uid] = {
          ...newItem(),
          ...b,
          status: "em_analise",
          motivo_display: b.motivo,
        });
      if (read) return view(x);
      check(view(x).pode_editar);
      if (del) {
        list.splice(list.indexOf(x), 1);
        return null;
      }
      if (op) x.status = op === "publicar" ? "publicado" : "rascunho";
      Object.assign(x, b, { atualizado_em: stamp() });
      if (b.tipos_ids)
        x.tipos = d.tags.filter((t) => b.tipos_ids.includes(t.id));
      if (guide) {
        x.total_passos = x.passos.length;
        x.primeiro_passo = x.passos[0];
        x.caminho_display =
          list.find((y) => y !== x && y.caminho === x.caminho)
            ?.caminho_display || x.caminho;
      }
      return view(x);
    }
    check(area === "comunidades", "Recurso indisponível na demonstração.");
    const eventView = (e) => ({
      ...e,
      eu_vou: e.going.includes(uid),
      presencas: e.going.length,
    });
    if (key === "encontros") {
      if (action) {
        const e = by(d.events, action);
        change(e.going, uid, !del);
        return eventView(e);
      }
      return d.events
        .filter(
          (e) =>
            !query.has("minhas") ||
            by(d.groups, e.comunidade_id)?.members.includes(uid),
        )
        .map(eventView);
    }
    if (!key || key === "minhas")
      return d.groups.map(groupView).filter((g) => !key || g.is_membro);
    if (key === "criar") {
      const g = {
        ...newItem(),
        ...b,
        owner: uid,
        members: [uid],
        mods: [],
        posts: [],
      };
      d.groups.unshift(g);
      return groupView(g);
    }
    const g = by(d.groups, key);
    check(g);
    const flags = groupView(g);
    if (!action) {
      if (!read) check(flags.is_moderador);
      if (del) {
        d.groups.splice(d.groups.indexOf(g), 1);
        d.events = d.events.filter((e) => e.comunidade_id !== g.id);
        return null;
      }
      if (b.remover_icone) g.icone = null;
      if (b.remover_banner) g.banner = null;
      return groupView(Object.assign(g, b));
    }
    if (action === "participar" || action === "sair") {
      check(!flags.fui_banido && g.owner !== uid);
      change(g.members, uid, action === "participar");
      if (action === "sair") change(g.mods, uid, false);
      return groupView(g);
    }
    if (action === "encontros") {
      if (read)
        return d.events.filter((e) => e.comunidade_id === g.id).map(eventView);
      check(flags.is_moderador);
      const e = {
        ...newItem(),
        ...b,
        comunidade_id: g.id,
        comunidade: g.nome,
        going: [],
        criado_por: me.nome,
      };
      d.events.push(e);
      return eventView(e);
    }
    if (action === "postagens") {
      function decorate(p, comment = false) {
        const who = user(p.autor_id);
        const likes = d.likes[(comment ? "c" : "p") + p.id] || [];
        const field = comment ? "respostas" : "comentarios";
        return {
          ...p,
          autor: who?.nome || p.autor,
          autor_foto: who?.foto,
          curtido_por_mim: likes.includes(uid),
          curtidas_count: likes.length,
          [field]: p[field].map((x) => decorate(x, true)),
        };
      }
      if (read) return g.posts.map((p) => decorate(p));
      check(flags.is_membro && !flags.minha_restricao);
      const item = {
        ...newItem(),
        ...b,
        autor: me.nome,
        autor_id: uid,
        autor_username: me.username,
      };
      if (!target) {
        const post = {
          ...item,
          comunidade: g.id,
          comentarios_count: 0,
          comentarios: [],
        };
        g.posts.unshift(post);
        return decorate(post);
      }
      const p = by(g.posts, target);
      const all = (items) => items.flatMap((x) => [x, ...all(x.respostas)]);
      const comment = cid && by(all(p.comentarios), cid);
      if (sub === "curtir" || last === "curtir") {
        const likes = (d.likes[comment ? "c" + cid : "p" + target] ??= []);
        change(likes, uid, !likes.includes(uid));
        return { curtido: likes.includes(uid), postagem: decorate(p) };
      }
      if (sub === "denunciar" || last === "denunciar") {
        const denuncia = {
          ...item,
          comunidade: g.id,
          postagem: p.id,
          postagem_titulo: p.titulo,
          postagem_conteudo: p.conteudo,
          postagem_autor: p.autor,
          postagem_criado_em: p.criado_em,
          comentario: comment?.id,
          comentario_conteudo: comment?.conteudo,
          comentario_autor: comment?.autor,
          denunciante: me.nome,
          alvo_tipo: comment ? "comentario" : "postagem",
          status: "pendente",
        };
        d.reports.push(denuncia);
        return { mensagem: "Denúncia simulada.", denuncia };
      }
      const parent = by(all(p.comentarios), b.parent);
      (parent ? parent.respostas : p.comentarios).push({
        ...item,
        postagem: p.id,
        parent: parent?.id ?? null,
        respostas: [],
        respostas_count: 0,
      });
      if (parent) parent.respostas_count++;
      p.comentarios_count++;
      return decorate(p);
    }
    check(flags.is_moderador || (action === "moderadores" && read));
    g.history ??= [];
    if (action === "moderacao") {
      const reports = d.reports.filter((r) => r.comunidade === g.id);
      if (read) {
        const pendentes = reports.filter((r) => r.status === "pendente");
        return {
          pendentes,
          pendentes_count: pendentes.length,
          analisadas_count: reports.length - pendentes.length,
        };
      }
      const r = by(reports, target);
      Object.assign(r, {
        status: sub === "aprovar" ? "aprovada" : "reprovada",
        analisado_em: stamp(),
        analisado_por: uid,
      });
      if (sub === "aprovar") {
        if (!r.comentario) g.posts = g.posts.filter((p) => p.id !== r.postagem);
        else {
          const prune = (items) =>
            items
              .filter((x) => x.id !== r.comentario)
              .map((x) => ({ ...x, respostas: prune(x.respostas) }));
          const post = by(g.posts, r.postagem);
          if (post) {
            post.comentarios = prune(post.comentarios);
            post.comentarios_count--;
          }
        }
      }
      return { denuncia: r, mensagem: "Análise salva neste navegador." };
    }
    if (action === "moderar") {
      const a = {
        ...newItem(),
        ...b,
        moderador: me.nome,
        tipo_display: b.tipo === "banir" ? "Banimento" : "Restrição",
        expira_em: b.duracao_dias
          ? new Date(Date.now() + b.duracao_dias * 86400000).toISOString()
          : null,
      };
      if (b.tipo === "banir") {
        change((g.banned ??= []), b.convivente_id, true);
        change(g.members, b.convivente_id, false);
        change(g.mods, b.convivente_id, false);
      }
      g.history.unshift(a);
      return a;
    }
    if (target && action === "membros")
      return g.history.filter((h) => h.convivente_id === +target);
    if (!read) {
      check(uid === g.owner);
      if (b.moderadores_ids)
        g.mods = b.moderadores_ids.filter((id) => id !== uid);
      else change(g.mods, Number(target || b.usuario_id), !del);
    }
    return g.members
      .map(user)
      .filter(Boolean)
      .map((u) => ({
        ...u,
        is_criador: g.owner === u.id,
        is_moderador: g.owner === u.id || g.mods.includes(u.id),
        restricao_ativa: restriction(g, u.id),
        acoes_count: g.history.filter((x) => x.convivente_id === u.id).length,
      }))
      .filter((u) => action !== "moderadores" || u.is_moderador);
  }

  const host = document.createElement("aside");
  document.body.append(host);
  const panel = host.attachShadow({ mode: "open" });
  panel.innerHTML = `<style>
  :host{font:15px/1.45 system-ui;color:#173850}
  button,select{font:inherit;cursor:pointer;color:inherit;border:1px solid #cedee6;border-radius:14px;background:white;padding:10px 14px}
  #open{position:fixed;top:42%;right:0;z-index:2147483640;background:#113d55;color:white;border:2px solid white;border-right:none;border-radius:18px 0 0 18px;font-weight:700;box-shadow:0 3px 15px #153d5425;padding:8px 10px;font-size:13px}
  dialog{border:0;color:inherit;border-radius:24px;width:min(370px,80vw);padding:24px;max-height:80dvh;box-shadow:0 24px 70px #10294244}
  dialog::backdrop{background:#07293f88}
  h2{margin:0 0 8px;line-height:1.2}p{margin:0 0 16px}
  #roles{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}
  button:hover{background:#e0f4f4}select{width:100%;margin:4px 0 12px}
  #go{background:#006961;color:white;width:100%;font-weight:bold}
  #close{float:right;padding:3px 10px}
  footer{display:flex;justify-content:space-between;gap:8px;margin-top:16px;font-size:13px}
  </style><button id="open">Demo</button><dialog aria-labelledby="title"><button id="close" aria-label="Fechar">×</button>
  <h2 id="title">Explore o TeVejo</h2><p>Dados fictícios. Suas alterações ficam neste navegador. Evite informações e senhas reais.</p><strong id="who"></strong>
  <div id="roles"></div><label>Outros perfis<select></select></label><button id="go">Entrar com este perfil</button>
  <footer><button id="guest">Visitar sem entrar</button><button id="reset">Restaurar exemplos</button></footer></dialog>`;
  const el = (s) => panel.querySelector(s);
  const dialog = el("dialog");
  el("#close").onclick = () => dialog.close();
  el("#guest").onclick = () => switchTo(null);
  el("#reset").onclick = async () => {
    if (
      confirm(
        "Apagar as alterações locais da demonstração e restaurar os exemplos?",
      )
    ) {
      await queue;
      await storage(null);
      for (const k of Object.keys(localStorage))
        if (k.startsWith("tevejo-guias-")) localStorage.removeItem(k);
      switchTo(null);
    }
  };
  el("#open").onclick = async () => {
    dialog.showModal();
    const d = await ready;
    el("#who").textContent = "Agora • " + (current(d)?.nome || "Visitante");
    el("#roles").replaceChildren();
    for (const [label, u] of [
      [
        "Convivente",
        d.users.find(
          (x) => x.is_convivente && !d.groups.some((g) => g.owner === x.id),
        ),
      ],
      ["Moderação", by(d.users, d.groups[0]?.owner)],
      ["Curadoria", d.users.find((x) => x.is_curador)],
      ["Administração", d.users.find((x) => x.is_admin)],
    ]) {
      if (!u) continue;
      const btn = document.createElement("button");
      btn.textContent = label;
      btn.onclick = () => switchTo(u);
      el("#roles").append(btn);
    }
    el("select").replaceChildren(
      ...[...d.users]
        .sort((a, b) => a.nome.localeCompare(b.nome))
        .map((u) => new Option(u.nome + " · " + u.username, u.id)),
    );
    el("#go").onclick = () => switchTo(by(d.users, el("select").value));
  };
  document.addEventListener("click", (e) => {
    if (e.target.closest?.("[data-demo]")) el("#open").click();
  });
})();

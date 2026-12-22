"""Adapta exclusivamente a árvore temporária preparada por build.sh."""
import json
import os
from pathlib import Path

assert Path.cwd() / 'public' == Path(os.environ['DEMO_OUT'])
src = Path('src')
for path in src.rglob('*'):
    if path.suffix in ('.ts', '.html', '.css'):
        path.write_text(path.read_text().replace('/assets/', '/TeVejo/assets/'))

config = Path('angular.json')
data = json.loads(config.read_text())
data['projects']['frontend-angular']['architect']['build']['configurations']['production']['optimization']['fonts']['inline'] = False
config.write_text(json.dumps(data))
index = src / 'index.html'
index.write_text(index.read_text().replace(
    '<script src="https://accounts.google.com/gsi/client" async defer></script>',
    '<script defer src="demo.js"></script>'))
app = src / 'app/app.config.ts'
code = app.read_text().replace('provideRouter(routes)', 'provideRouter(routes, withHashLocation())')
code = code.replace('withInterceptors([authInterceptor])', 'withInterceptors([localApi])')
app.write_text("""import { withHashLocation } from '@angular/router';
import { HttpInterceptorFn, HttpResponse, HttpErrorResponse } from '@angular/common/http';
import { from, map, catchError, throwError } from 'rxjs';
const localApi: HttpInterceptorFn = (req, next) => {
  if (!req.url.startsWith('/api/')) return next(req);
  return from((window as any).demoRequest(req.method, req.urlWithParams, req.body) as Promise<unknown>)
    .pipe(map(body => new HttpResponse({ body })), catchError(err =>
      throwError(() => new HttpErrorResponse({status: 400, error: { detail: err.message, mensagem: err.message }}))));
};
""" + code)
auth = src / 'app/core/auth.service.ts'
auth.write_text(auth.read_text().replace("'tevejo_", "'tvpages_"))

# Não exibir formulários de autenticação reais no domínio da demonstração.
screens = src / 'app/pages'
login = screens / 'login/login.html'
html = login.read_text().replace('Entre com seu usuário ou e-mail.', 'Use um perfil fictício. Não é preciso informar senha.')
login.write_text(html[:html.index('<form')] + """
<button type="button" data-demo class="tv-btn tv-btn-primary tv-btn-lg w-full">Escolher perfil de demonstração</button>
""" + html[html.index('</form>')+7:])
signup = screens / 'cadastro/cadastro.html'
html = signup.read_text()
signup.write_text(html[:html.index('<div>', html.index('placeholder="seu_usuario"'))] + """
</div><p>Use apenas dados fictícios. A conta ficará neste navegador, sem senha.</p>
""" + html[html.index('@if (erro();'):])
model = signup.with_suffix('.ts')
model.write_text(model.read_text().replace("email = ''", "email = 'local@example.invalid'")
                 .replace("password = ''", "password = 'simulado'").replace("confirmacao = ''", "confirmacao = 'simulado'"))
maps = src / 'app/shared/mapa/mapa.service.ts'
maps.write_text(maps.read_text().replace('return await this.servicosDoBackend(centro, raioMetros);', 'return await this.servicosDoOverpass(centro, raioMetros);').replace('} catch {\n      return this.servicosDoOverpass(centro, raioMetros);','} catch (error) {\n      throw error;'))
about = screens / 'sobre-nos/sobre-nos.html'
html = about.read_text()
about.write_text(html[:html.index('<p>',html.index('id="contato"'))] + '</div><p>O envio de mensagens está desativado nesta demonstração.</p>' + html[html.index('</form>')+7:])

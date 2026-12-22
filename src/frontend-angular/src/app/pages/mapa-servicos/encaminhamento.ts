import type { ServicoSaude } from '../../shared/mapa/mapa.service';

export const ESPECIALIDADES = [
  {
    id: 'fisioterapia',
    nome: 'Fisioterapia',
    icone: 'fa-person-walking',
    termos: /\b(fisioterap\w*|physiotherap\w*)\b/,
  },
  {
    id: 'fonoaudiologia',
    nome: 'Fonoaudiologia',
    icone: 'fa-comment-dots',
    termos: /\b(fonoaudiolog\w*|speech (therap\w*|language pathology))\b/,
  },
  {
    id: 'terapia-ocupacional',
    nome: 'Terapia ocupacional',
    icone: 'fa-hand-holding-heart',
    termos: /\b(terapia ocupacional|occupational therap\w*)\b/,
  },
  {
    id: 'psicologia',
    nome: 'Psicologia',
    icone: 'fa-brain',
    termos: /\b(psicolog\w*|psycholog\w*|psychotherap\w*)\b/,
  },
  {
    id: 'psiquiatria',
    nome: 'Psiquiatria',
    icone: 'fa-heart-pulse',
    termos: /\b(psiquiatr\w*|psychiatr\w*)\b/,
  },
  {
    id: 'neurologia',
    nome: 'Neurologia',
    icone: 'fa-stethoscope',
    termos: /\b(neurolog\w*|neuropediatr\w*)\b/,
  },
  { id: 'pediatria', nome: 'Pediatria', icone: 'fa-child', termos: /\b(pediatr\w*|paediatr\w*)\b/ },
  {
    id: 'enfermagem',
    nome: 'Enfermagem',
    icone: 'fa-user-nurse',
    termos: /\b(enfermagem|nurses?|nursing)\b/,
  },
  {
    id: 'odontologia',
    nome: 'Odontologia',
    icone: 'fa-tooth',
    termos: /\b(odontolog\w*|dentist\w*|dentari\w*)\b/,
  },
  {
    id: 'nutricao',
    nome: 'Nutrição',
    icone: 'fa-apple-whole',
    termos: /\b(nutrica[o]|nutricion\w*|nutrition\w*|dietiti\w*)\b/,
  },
  {
    id: 'medicina-familia',
    nome: 'Medicina de família e clínica geral',
    icone: 'fa-stethoscope',
    termos:
      /\b(medicina de familia|clinica geral|general practice|general practitioner|family medicine)\b/,
  },
  { id: 'cardiologia', nome: 'Cardiologia', icone: 'fa-heart-pulse', termos: /\b(cardiolog\w*)\b/ },
  {
    id: 'ginecologia',
    nome: 'Ginecologia e obstetrícia',
    icone: 'fa-stethoscope',
    termos: /\b(ginecolog\w*|gynecolog\w*|obstetr\w*)\b/,
  },
] as const;

export const TIPOS_UNIDADE = [
  {
    id: 'farmacia',
    nome: 'Farmácias e drogarias',
    icone: 'fa-pills',
    termos: /\b(farmacias?|drogarias?|pharmac(y|ies)|drugstores?)\b/,
  },
  { id: 'hospital', nome: 'Hospitais', icone: 'fa-hospital', termos: /\bhospita(l|is)\b/ },
  {
    id: 'ubs',
    nome: 'UBS e unidades de saúde da família',
    icone: 'fa-house-medical',
    termos: /\b(ubs|usf|unidade basica de saude|unidade de saude da familia|posto de saude)\b/,
  },
  {
    id: 'upa',
    nome: 'UPA e pronto atendimento',
    icone: 'fa-truck-medical',
    termos:
      /\b(upa|unidade de pronto atendimento|pronto atendimento|pronto socorro|emergency ward)\b/,
  },
  {
    id: 'clinica',
    nome: 'Clínicas e consultórios',
    icone: 'fa-stethoscope',
    termos: /\b(clinic\w*|consultorio\w*|doctors)\b/,
  },
  {
    id: 'enfermaria',
    nome: 'Enfermarias',
    icone: 'fa-bed',
    termos: /\b(enfermaria\w*|infirmary|inpatient ward)\b/,
  },
  {
    id: 'caps',
    nome: 'CAPS e atenção psicossocial',
    icone: 'fa-brain',
    termos: /\b(caps\w*|centro de atencao psicossocial)\b/,
  },
  {
    id: 'reabilitacao',
    nome: 'Centros de reabilitação',
    icone: 'fa-person-walking',
    termos: /\b(centro (especializado em|de) reabilitacao|rehabilitation|cer)\b/,
  },
  {
    id: 'laboratorio',
    nome: 'Laboratórios de análises',
    icone: 'fa-flask',
    termos: /\b(laboratorio\w*|laboratory)\b/,
  },
] as const;

export const GRUPOS_FILTRO = [
  { nome: 'Tipos de unidade', opcoes: TIPOS_UNIDADE },
  { nome: 'Especialidades', opcoes: ESPECIALIDADES },
] as const;

export const PERGUNTAS = [
  {
    nome: 'Primeiro atendimento',
    icone: 'fa-calendar-check',
    texto: 'Gostaria de saber como funciona o primeiro atendimento e como posso agendar.',
  },
  {
    nome: 'Faixa etária atendida',
    icone: 'fa-users',
    texto: 'Quais faixas etárias vocês atendem? Há atendimento para pessoas autistas?',
  },
  {
    nome: 'Documentos necessários',
    icone: 'fa-file-lines',
    texto:
      'É preciso levar algum documento no primeiro atendimento? Se for necessário enviar algo antes, qual canal da clínica vocês indicam?',
  },
] as const;

function normalizarDescricao(partes: (string | null | undefined)[]): string {
  return partes
    .join(' ')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[_-]/g, ' ');
}

export function classificacoesDoServico(servico: ServicoSaude) {
  const especialidade = normalizarDescricao([servico.nome, servico.especialidade]);
  const unidade = normalizarDescricao([servico.nome, servico.tipoUnidade]);
  return [
    ...TIPOS_UNIDADE.filter(({ termos }) => termos.test(unidade)).map((tipo) =>
      tipo.id === 'farmacia'
        ? { ...tipo, nome: /\b(drogarias?|drugstores?)\b/.test(unidade) ? 'Drogaria' : 'Farmácia' }
        : tipo,
    ),
    ...ESPECIALIDADES.filter(({ termos }) => termos.test(especialidade)),
  ];
}

function numeroTelefone(valor: string | null | undefined): string | null {
  const primeiro = valor?.split(';')[0].trim() ?? '';
  if (!/^\+?[\d\s().-]+$/.test(primeiro)) return null;
  const digitos = primeiro.replace(/\D/g, '');
  return /^\d{8,15}$/.test(digitos) ? (primeiro.startsWith('+') ? '+' : '') + digitos : null;
}

export function canaisDoServico(servico: ServicoSaude) {
  const email = servico.email?.split(';')[0].trim();
  const telefone = numeroTelefone(servico.telefone);
  const whatsapp = numeroTelefone(servico.whatsapp?.replace(/^https:\/\/wa\.me\//i, ''));
  const digitosWhatsApp = whatsapp?.replace(/^\+/, '') ?? '';
  const numeroWhatsApp = /^55\d{10,11}$/.test(digitosWhatsApp)
    ? digitosWhatsApp
    : /^[1-9]\d{9,10}$/.test(digitosWhatsApp)
      ? '55' + digitosWhatsApp
      : null;
  return {
    email: email && /^[a-z0-9._+%-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+$/i.test(email) ? email : null,
    telefone,
    whatsapp: numeroWhatsApp,
    site: servico.site && /^https?:\/\/[a-z0-9]/i.test(servico.site) ? servico.site : null,
  };
}

export function linkEmail(email: string, mensagem: string): string {
  const [local, dominio] = email.split('@');
  return `mailto:${encodeURIComponent(local)}@${dominio}?subject=${encodeURIComponent('Informações sobre atendimento')}&body=${encodeURIComponent(mensagem)}`;
}

export function linkWhatsApp(numero: string, mensagem: string): string {
  return `https://wa.me/${numero}?text=${encodeURIComponent(mensagem)}`;
}

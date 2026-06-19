#!/usr/bin/env node
/**
 * ═══════════════════════════════════════════════════════════════
 *  TAVOLA DEI SANTI — Deploy + DNS Script
 *  Deploya su Vercel e aggiorna i DNS di GoDaddy automaticamente
 * ═══════════════════════════════════════════════════════════════
 * 
 * COME OTTENERE LE CREDENZIALI:
 * 
 * 1. VERCEL TOKEN:
 *    → Vai su https://vercel.com/account/tokens
 *    → Crea un nuovo token → copia il valore
 * 
 * 2. GODADDY API KEY + SECRET:
 *    → Vai su https://developer.godaddy.com/keys
 *    → Crea una Production key
 *    → Copia API Key e API Secret
 * 
 * USO:
 *   node deploy-dns.js
 * 
 * Oppure con variabili d'ambiente:
 *   VERCEL_TOKEN=xxx GODADDY_KEY=yyy GODADDY_SECRET=zzz node deploy-dns.js
 */

const https  = require('https');
const { execSync } = require('child_process');
const readline = require('readline');

// ── Configurazione ──────────────────────────────────────────────
const DOMAIN      = 'tavoladeisanti.com';
const PROJECT_DIR = __dirname;

// Vercel IPs per dominio custom
const VERCEL_A_IP   = '76.76.21.21';
const VERCEL_CNAME  = 'cname.vercel-dns.com';

// GoDaddy API
const GODADDY_API = 'api.godaddy.com';

// ── Colori terminale ────────────────────────────────────────────
const C = {
  reset: '\x1b[0m', bold: '\x1b[1m',
  green: '\x1b[32m', red: '\x1b[31m', yellow: '\x1b[33m',
  blue: '\x1b[34m', cyan: '\x1b[36m', magenta: '\x1b[35m'
};
const log = {
  ok:   (m) => console.log(`${C.green}  ✓${C.reset} ${m}`),
  err:  (m) => console.log(`${C.red}  ✗${C.reset} ${m}`),
  info: (m) => console.log(`${C.blue}  →${C.reset} ${m}`),
  warn: (m) => console.log(`${C.yellow}  ⚠${C.reset} ${m}`),
  step: (m) => console.log(`\n${C.bold}${C.cyan}◆ ${m}${C.reset}`),
  head: (m) => console.log(`\n${C.bold}${C.magenta}═══ ${m} ═══${C.reset}\n`),
};

// ── Credenziali ─────────────────────────────────────────────────
const CREDS = {
  vercelToken:    process.env.VERCEL_TOKEN    || '',
  godaddyKey:     process.env.GODADDY_KEY     || '',
  godaddySecret:  process.env.GODADDY_SECRET  || '',
};

async function promptCredentials() {
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  const ask = (q) => new Promise(r => rl.question(q, r));

  log.head('CONFIGURAZIONE CREDENZIALI');
  console.log('  Inserisci le tue credenziali. Vengono usate solo localmente.\n');

  if (!CREDS.vercelToken) {
    console.log(`  ${C.blue}Vercel Token${C.reset}: https://vercel.com/account/tokens`);
    CREDS.vercelToken = (await ask('  › Vercel Token: ')).trim();
  }
  if (!CREDS.godaddyKey) {
    console.log(`\n  ${C.blue}GoDaddy API Key${C.reset}: https://developer.godaddy.com/keys`);
    CREDS.godaddyKey = (await ask('  › GoDaddy API Key: ')).trim();
  }
  if (!CREDS.godaddySecret) {
    CREDS.godaddySecret = (await ask('  › GoDaddy API Secret: ')).trim();
  }
  rl.close();
}

// ── HTTP Helper ─────────────────────────────────────────────────
function httpRequest(options, body = null) {
  return new Promise((resolve, reject) => {
    const req = https.request(options, (res) => {
      let data = '';
      res.on('data', (chunk) => data += chunk);
      res.on('end', () => {
        try { resolve({ status: res.statusCode, body: JSON.parse(data), headers: res.headers }); }
        catch { resolve({ status: res.statusCode, body: data, headers: res.headers }); }
      });
    });
    req.on('error', reject);
    if (body) req.write(typeof body === 'string' ? body : JSON.stringify(body));
    req.end();
  });
}

// ── GoDaddy DNS Functions ────────────────────────────────────────
function godaddyHeaders() {
  return {
    'Authorization': `sso-key ${CREDS.godaddyKey}:${CREDS.godaddySecret}`,
    'Content-Type':  'application/json',
    'Accept':        'application/json',
  };
}

async function getDnsRecords() {
  log.info(`Recupero record DNS attuali per ${DOMAIN}...`);
  const res = await httpRequest({
    hostname: GODADDY_API, path: `/v1/domains/${DOMAIN}/records`,
    method: 'GET', headers: godaddyHeaders()
  });
  if (res.status !== 200) throw new Error(`GoDaddy API error ${res.status}: ${JSON.stringify(res.body)}`);
  return res.body;
}

async function upsertDnsRecord(type, name, data, ttl = 600) {
  log.info(`Aggiornamento ${type} record: ${name} → ${data}`);
  const res = await httpRequest({
    hostname: GODADDY_API,
    path: `/v1/domains/${DOMAIN}/records/${type}/${encodeURIComponent(name)}`,
    method: 'PUT',
    headers: { ...godaddyHeaders(), 'Content-Length': Buffer.byteLength(JSON.stringify([{ data, ttl }])) }
  }, [{ data, ttl }]);

  if (res.status >= 400) {
    throw new Error(`Errore aggiornamento ${type}/${name}: ${res.status} ${JSON.stringify(res.body)}`);
  }
  log.ok(`${type} ${name} → ${data} aggiornato (TTL: ${ttl}s)`);
}

async function updateGoDaddyDns(vercelDomain) {
  log.step('AGGIORNAMENTO DNS GODADDY');
  
  // Mostra record attuali
  const current = await getDnsRecords();
  const aRecords     = current.filter(r => r.type === 'A');
  const cnameRecords = current.filter(r => r.type === 'CNAME');
  
  console.log('\n  Record attuali:');
  aRecords.forEach(r => log.info(`  A     ${r.name} → ${r.data}`));
  cnameRecords.forEach(r => log.info(`  CNAME ${r.name} → ${r.data}`));

  // Aggiorna A record per @ (root domain)
  await upsertDnsRecord('A', '@', VERCEL_A_IP, 600);
  
  // Aggiorna CNAME per www
  await upsertDnsRecord('CNAME', 'www', VERCEL_CNAME, 600);

  log.ok('DNS GoDaddy aggiornati con successo!');
  console.log(`\n  ${C.yellow}Nota: La propagazione DNS richiede 5-60 minuti${C.reset}`);
}

// ── Vercel Deploy Functions ──────────────────────────────────────
async function vercelAddDomain(projectId) {
  log.step('AGGIUNTA DOMINIO CUSTOM A VERCEL');
  log.info(`Aggiunta di ${DOMAIN} al progetto Vercel...`);
  
  const res = await httpRequest({
    hostname: 'api.vercel.com',
    path: `/v9/projects/${projectId}/domains`,
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${CREDS.vercelToken}`,
      'Content-Type': 'application/json',
      'Content-Length': Buffer.byteLength(JSON.stringify({ name: DOMAIN }))
    }
  }, { name: DOMAIN });

  if (res.status === 409) { log.warn(`Dominio ${DOMAIN} già configurato su Vercel`); return; }
  if (res.status >= 400)  { log.warn(`Attenzione aggiunta dominio: ${res.status} ${JSON.stringify(res.body)}`); return; }
  log.ok(`Dominio ${DOMAIN} aggiunto a Vercel`);

  // Aggiunge anche www
  await httpRequest({
    hostname: 'api.vercel.com',
    path: `/v9/projects/${projectId}/domains`,
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${CREDS.vercelToken}`,
      'Content-Type': 'application/json',
      'Content-Length': Buffer.byteLength(JSON.stringify({ name: `www.${DOMAIN}` }))
    }
  }, { name: `www.${DOMAIN}` });
  log.ok(`Dominio www.${DOMAIN} aggiunto a Vercel`);
}

async function getVercelProject(name) {
  const res = await httpRequest({
    hostname: 'api.vercel.com', path: `/v9/projects/${name}`,
    method: 'GET', headers: { 'Authorization': `Bearer ${CREDS.vercelToken}` }
  });
  if (res.status === 200) return res.body;
  return null;
}

// ── Deploy via CLI ───────────────────────────────────────────────
async function deployToVercel() {
  log.step('DEPLOY SU VERCEL');
  log.info('Esecuzione deploy con npx vercel...');

  try {
    const output = execSync(
      `npx vercel --token ${CREDS.vercelToken} --yes --prod --cwd "${PROJECT_DIR}"`,
      { encoding: 'utf8', stdio: 'pipe', cwd: PROJECT_DIR }
    );
    
    // Estrae URL dal output
    const urlMatch = output.match(/https:\/\/[^\s]+\.vercel\.app/);
    const deployUrl = urlMatch ? urlMatch[0] : null;
    
    log.ok('Deploy completato!');
    if (deployUrl) log.ok(`URL: ${deployUrl}`);
    
    return deployUrl;
  } catch (err) {
    const output = err.stdout || err.stderr || err.message;
    const urlMatch = output.match(/https:\/\/[^\s]+\.vercel\.app/);
    if (urlMatch) {
      log.ok('Deploy completato!');
      log.ok(`URL: ${urlMatch[0]}`);
      return urlMatch[0];
    }
    throw new Error(`Deploy fallito: ${output.slice(0, 500)}`);
  }
}

async function getProjectIdFromDeploy(deployUrl) {
  // Estrae project name dall'URL Vercel
  const match = deployUrl?.match(/https:\/\/([^.]+)/);
  if (!match) return null;
  const slug = match[1].replace(/-[a-z0-9]{8,}$/, ''); // Rimuove hash deploy
  const project = await getVercelProject(slug);
  return project?.id || null;
}

// ── Main ─────────────────────────────────────────────────────────
async function main() {
  console.log(`\n${C.bold}${C.magenta}`);
  console.log('  ████████╗ █████╗ ██╗   ██╗ ██████╗ ██╗      █████╗');
  console.log('     ██╔══╝██╔══██╗██║   ██║██╔═══██╗██║     ██╔══██╗');
  console.log('     ██║   ███████║██║   ██║██║   ██║██║     ███████║');
  console.log('     ██║   ██╔══██║╚██╗ ██╔╝██║   ██║██║     ██╔══██║');
  console.log('     ██║   ██║  ██║ ╚████╔╝ ╚██████╔╝███████╗██║  ██║');
  console.log('     ╚═╝   ╚═╝  ╚═╝  ╚═══╝   ╚═════╝ ╚══════╝╚═╝  ╚═╝');
  console.log(`${C.reset}`);
  console.log(`  ${C.bold}Tavola dei Santi — Deploy & DNS Automation${C.reset}`);
  console.log(`  Dominio: ${C.cyan}${DOMAIN}${C.reset}\n`);

  // Ottieni credenziali
  await promptCredentials();
  
  if (!CREDS.vercelToken)   { log.err('Vercel Token mancante. Impossibile continuare.'); process.exit(1); }
  if (!CREDS.godaddyKey)    { log.err('GoDaddy API Key mancante. Impossibile continuare.'); process.exit(1); }
  if (!CREDS.godaddySecret) { log.err('GoDaddy API Secret mancante. Impossibile continuare.'); process.exit(1); }

  try {
    // STEP 1: Deploy su Vercel
    const deployUrl = await deployToVercel();
    
    // STEP 2: Aggiungi dominio custom a Vercel
    const projectId = await getProjectIdFromDeploy(deployUrl);
    if (projectId) {
      await vercelAddDomain(projectId);
    } else {
      log.warn('Impossibile determinare il project ID automaticamente.');
      log.info(`Vai su https://vercel.com/dashboard → Il tuo progetto → Domains → aggiungi ${DOMAIN}`);
    }

    // STEP 3: Aggiorna DNS GoDaddy
    await updateGoDaddyDns(deployUrl);

    // ── Riepilogo finale ──────────────────────────────────────
    log.head('🎉 COMPLETATO!');
    console.log(`  ${C.bold}Il tuo e-commerce è online!${C.reset}\n`);
    console.log(`  ${C.green}Deploy URL:${C.reset}  ${deployUrl || 'controlla su vercel.com'}`);
    console.log(`  ${C.green}Dominio:${C.reset}     https://${DOMAIN} (attivo in 5-60 minuti)`);
    console.log(`  ${C.green}WWW:${C.reset}         https://www.${DOMAIN}`);
    console.log(`\n  ${C.yellow}Record DNS configurati:${C.reset}`);
    console.log(`    A     @    → ${VERCEL_A_IP}`);
    console.log(`    CNAME www  → ${VERCEL_CNAME}`);
    console.log(`\n  ${C.blue}Prossimi passi:${C.reset}`);
    console.log(`    1. Aspetta 5-60 minuti per la propagazione DNS`);
    console.log(`    2. Verifica su: https://dnschecker.org/#A/${DOMAIN}`);
    console.log(`    3. Controlla SSL su: https://${DOMAIN}\n`);

  } catch (err) {
    log.err('Errore durante il processo:');
    console.error(`  ${C.red}${err.message}${C.reset}`);
    console.log('\n  Per assistenza: tavoladeisanti@gmail.com');
    process.exit(1);
  }
}

main();

const http = require('http');
const querystring = require('querystring');

function post(path, data) {
  return new Promise((resolve, reject) => {
    const postData = querystring.stringify(data);
    const opts = { method: 'POST', hostname: 'localhost', port: 3010, path, headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'Content-Length': Buffer.byteLength(postData) } };
    const req = http.request(opts, res => {
      const setCookie = res.headers['set-cookie'];
      let body = '';
      res.on('data', c => body += c);
      res.on('end', () => resolve({ statusCode: res.statusCode, headers: res.headers, body, setCookie }));
    });
    req.on('error', reject);
    req.write(postData);
    req.end();
  });
}

function get(path, cookie) {
  return new Promise((resolve, reject) => {
    const opts = { method: 'GET', hostname: 'localhost', port: 3010, path, headers: {} };
    if (cookie) opts.headers['Cookie'] = cookie;
    http.get(opts, res => {
      let data = '';
      res.on('data', c => data += c);
      res.on('end', () => resolve({ statusCode: res.statusCode, headers: res.headers, body: data }));
    }).on('error', reject);
  });
}

(async ()=>{
  try {
    const login = await post('/login', { identifier: 'dev', password: 'devpass' });
    console.log('login status', login.statusCode);
    const cookie = (login.setCookie || [])[0];
    console.log('cookie', cookie);
    const db = await get('/api/db', cookie);
    console.log('db status', db.statusCode);
    console.log('db body', db.body.slice(0,200));
  } catch (e) { console.error(e); process.exit(1); }
})();

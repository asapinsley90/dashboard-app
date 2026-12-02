const http = require('http');
http.get('http://localhost:3010/api/db', res => {
  console.log('status', res.statusCode);
  let data = '';
  res.on('data', c => data += c);
  res.on('end', () => { console.log('body:\n', data); });
}).on('error', e => console.error('err', e));

import {createServer} from 'node:http';

createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/api/health') {
    res.writeHead(200, {'Content-Type': 'application/json; charset=utf-8'});
    return res.end(JSON.stringify({status: 'ok'}));
  }
  res.writeHead(404, {'Content-Type': 'application/json; charset=utf-8'});
  res.end(JSON.stringify({error: '接口不存在'}));
}).listen(3002, '127.0.0.1');

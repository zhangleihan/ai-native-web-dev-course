import express from 'express';
import {randomUUID} from 'node:crypto';

const app = express();
app.use(express.json({limit: '32kb'}));


app.use((req, res, next) => {
  const started = Date.now();
  res.once('finish', () => console.log(req.method, req.path, res.statusCode, Date.now() - started));
  next();
});

app.get('/api/health', (req, res) => res.json({status: 'ok'}));

const cases = [
  {id: 'demo-1', title: '链路中断', industry: '通信', difficulty: 'beginner'},
  {id: 'demo-2', title: '巡检记录缺失', industry: '电力', difficulty: 'intermediate'},
];

app.get('/api/cases', (req, res) => {
  res.json({items: cases, total: cases.length});
});

app.get('/api/cases/:id', (req, res) => {
  const item = cases.find(item => item.id === req.params.id);
  if (!item) return res.status(404).json({error: {code: 'NOT_FOUND', message: '案例不存在'}});
  res.json(item);
});

app.post('/api/cases', (req, res) => {
  const body = req.body;
  const allowed = ['title', 'industry', 'difficulty'];
  const valid = body && typeof body === 'object' && !Array.isArray(body)
    && Object.keys(body).every(key => allowed.includes(key))
    && typeof body.title === 'string' && body.title.trim().length > 0 && body.title.trim().length <= 100
    && typeof body.industry === 'string' && body.industry.trim().length > 0 && body.industry.trim().length <= 50
    && ['beginner', 'intermediate', 'advanced'].includes(body.difficulty);
  if (!valid) return res.status(400).json({error: {code: 'VALIDATION_ERROR', message: '案例字段不合法'}});
  const item = {id: randomUUID(), title: body.title.trim(),
    industry: body.industry.trim(), difficulty: body.difficulty};
  cases.push(item);
  res.location(`/api/cases/${item.id}`).status(201).json(item);
});

const found = allItems.filter(item => item.title.includes(kw)
  && (!industry || item.industry === industry)
  && (!difficulty || item.difficulty === difficulty));
const result = {items: found.slice(offset, offset + limit), total: found.length, offset, limit};


app.use((req, res) => res.status(404).json({error: {code: 'NOT_FOUND', message: '接口不存在'}}));

app.use((err, req, res, next) => {
  if (res.headersSent) return next(err);
  const status = err.type === 'entity.too.large' ? 413
    : err.type === 'entity.parse.failed' ? 400 : 500;
  res.status(status).json({error: {code: 'REQUEST_ERROR', message: status === 500 ? '服务暂不可用' : '请求体不合法或过大'}});
});


app.listen(3002, '127.0.0.1');

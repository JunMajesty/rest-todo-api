# API 接口文档

基于真实路由，路径与上游一致。所有端点需 Basic Auth（`miguel` / `python`），未授权返回 403。

| 方法 | 路径 | 说明 | 成功状态 |
| --- | --- | --- | --- |
| GET | `/todo/api/v1.0/tasks` | 列出全部任务 | 200 |
| POST | `/todo/api/v1.0/tasks` | 新建任务 | 201 |
| GET | `/todo/api/v1.0/tasks/<id>` | 按 id 读取 | 200 / 404 |
| PUT | `/todo/api/v1.0/tasks/<id>` | 更新任务 | 200 / 404 |
| DELETE | `/todo/api/v1.0/tasks/<id>` | 删除任务 | 200 / 404 |

## 字段

- `title`: string，必填（新建时缺失 → 400）
- `description`: string，可选
- `done`: boolean（本 fork 修正为显式 bool 类型）

## 校验行为（测试实测）

- 无认证头或错误密码 → 403
- 新建缺 title → 400
- 读取/更新/删除不存在的 id → 404

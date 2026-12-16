# rest-todo-api

基于真实开源项目 [`miguelgrinberg/REST-tutorial`](https://github.com/miguelgrinberg/REST-tutorial) 的 fork 改造。上游是 Miguel Grinberg 的 REST API 教程代码（`rest-server-v2.py`）。

- 上游作者：Miguel Grinberg
- 上游许可证：MIT（见 `LICENSE`）
- 本仓库保留上游 MIT 许可与版权声明
- 路由形态与 Basic Auth 设计归功于原作者

## 上游的真实问题（可在 `rest-server-v2.py` 核对）

| 项目 | 上游 | 本 fork |
| --- | --- | --- |
| 数据存储 | 模块级 Python 列表，进程重启即丢失 | SQLite + SQLAlchemy，持久化 |
| 按 id 查询 | 线性扫描整个列表，O(n) | 主键查询，走索引 |
| `done` 字段 | reqparse 未声明类型，解析为字符串 | 显式 `type=bool` |
| 应用结构 | 全局 `app` + 模块级列表 | 应用工厂 `create_app()` |
| 测试 | 无 | 8 个集成测试，100% 覆盖率 |

## 本地运行

```bash
pip install flask flask-restful flask-sqlalchemy flask-httpauth pytest pytest-cov
python -c "from app import create_app; create_app().run()"
```

认证沿用上游：`miguel` / `python`（仅用于示例，生产应替换为真实用户库）。

## 复现验证

```bash
python -m pytest tests/ --cov=app --cov-report=term-missing -q
python scripts/benchmark.py
```

## 已验证结果

- 8 个集成测试通过，覆盖率 100%（79 语句），见 `docs/coverage_report.txt`
- 5 万行数据下，上游式 O(n) 列表扫描 335.284 ms，主键查询 0.324 ms，约 1036 倍，见 `docs/benchmark_raw.txt`
- 数字来自本机单次运行，仅代表该环境

## 文档

`docs/API.md`、`docs/ERD.md`、`docs/ARCHITECTURE.md`、`docs/PERFORMANCE.md`

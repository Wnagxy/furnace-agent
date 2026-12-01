# 炉知 · 高炉分析工作台

`furnace_agent/` 包含 FastAPI 服务、Web 界面、账号管理和分析流程。`config/` 存放共用配置，`domain_skills/` 存放运行时读取的分析说明。`scripts/` 保留启动、查询、迁移历史归属和恢复报告的运维工具。

## 本地运行

从项目根目录使用 Python 3.11 或以上版本。在新的 Windows 环境中创建虚拟环境并安装依赖：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install -e ".[offline,hwp]"
```

启动前需要单独准备以下资源：

- 使用 `git submodule update --init --recursive` 获取锁定版本的 `hermes-agent/`。单独安装并启动 Hermes 网关，在炉知侧配置其 URL 和 API 密钥。
- 仓库附带 `knowledge/wiki/` 的运行内容和论文文本，PDF 等原始附件可按授权另行同步。默认使用该目录，也可设置 `BF_WIKI_PATH`。启动器会检查其中的 `.hermes.md`、`SCHEMA.md` 和 `index.md`。
- 高炉运行数据包和所需算法服务。将 `BF_RUNTIME_PACKAGE` 指向部署机的数据包目录。HWP 使用随仓库提交的图谱时，将 `BF_HWP_GRAPH_PATH` 设为 `knowledge/hwp/graph.semantic.json`，并准备对应图数据的 Neo4j 实例和构建向量索引的本地模型。
- 通过环境或 Hermes 配置提供服务地址与凭据。可参考 `.env.example`，PowerShell 不会自动加载该文件。

```powershell
.\.venv\Scripts\python.exe -m furnace_agent.interfaces.accounts_admin create-admin --username admin
.\scripts\start_dual_layer.ps1 -OuterModel '替换为已配置的模型名'
```

创建管理员命令用于首次部署。启动后在本机打开 `http://127.0.0.1:8000/`。服务器部署使用单实例，HTTPS 反向代理下设置 `BF_AUTH_COOKIE_SECURE=true`。

## 数据与版本恢复

账号与历史保存在持久化目录 `var/`，历史导出和迁移备份位于 `output/`。在服务器上分别配置和备份这些目录。切换代码版本时保留当前数据库，恢复数据库前停止服务并备份当前数据。

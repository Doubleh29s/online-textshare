# online textshare - 在线文本分享

online textshare 是一个基于 Python FastAPI 框架构建的轻量级、自托管的在线文本/笔记分享应用。它提供了一个简洁的界面来创建、编辑、管理和分享您的文本片段，所有数据都存储在本地，确保隐私和控制权。

## ✨ 功能特性

- **用户认证**: 通过简单的密码登录，保护您的笔记内容。
- **暴力破解保护**: 登录失败次数过多将暂时锁定，增强安全性。
- **笔记管理**: 在仪表盘集中查看、创建、编辑和删除所有笔记。
- **简洁编辑器**: 提供一个干净、无干扰的界面来编辑您的文本内容。
- **密码修改**: 登录后可以轻松修改管理员密码。
- **JSON 数据存储**: 使用单个 `data.json` 文件存储所有数据，便于备份和迁移。
- **Docker 支持**: 提供 Dockerfile，支持一键构建和部署。

## 🛠️ 技术栈

- **后端**: Python 3, FastAPI, Uvicorn
- **前端**: Jinja2, Materialize CSS
- **数据存储**: 本地 JSON 文件
- **部署**: Docker

## 🚀 快速开始

您可以选择两种方式来运行此应用：通过 Docker (推荐) 或在本地手动设置。

### 方式一：使用 Docker 运行 (推荐)

这是最简单、最快捷的部署方式。确保您的系统已经安装了 Docker。

1.  **克隆仓库**
    ```bash
    git clone 
    cd online_textshare
    ```

2.  **构建 Docker 镜像**
    在项目根目录中，执行以下命令来构建镜像：
    ```bash
    docker build -t online-textshare .
    ```

3.  **运行 Docker 容器**
    使用以下命令在后台启动容器，并将应用的 `8000` 端口映射到主机的 `7000` 端口：
    ```bash
    docker run -d -p 7000:8000 --name online-textshare-container online-textshare
    ```
    - `-d`: 后台运行
    - `-p 7000:8000`: 将主机的 7000 端口映射到容器的 8000 端口
    - `--name`: 为容器指定一个易于管理的名称

4.  **访问应用**
    打开浏览器，访问 `http://localhost:7000/notes` 即可开始使用。

### 方式二：本地手动部署

如果您希望在本地直接运行，请按照以下步骤操作。

1.  **克隆仓库**
    ```bash
    git clone 
    cd online_textshare
    ```

2.  **创建并激活虚拟环境**
    ```bash
    # For Linux/macOS
    python3 -m venv venv
    source venv/bin/activate

    # For Windows
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **安装依赖**
    ```bash
    pip install -r requirements.txt
    ```

4.  **配置模板文件**
    项目根目录中已包含 `.env` 和 `data.json` 两个空的模板文件。在启动前，您需要手动填充它们。

    **重要安全提示：** 这两个文件用于存储您的个人密钥和数据。请确保不要将填充后的文件提交到任何公共版本库（如 GitHub）中，以免信息泄露。

    - **`.env` 文件**: 打开此文件，并根据以下格式设置您的会话密钥。
      ```
      SECRET_KEY=your_strong_random_secret_key
      ```
      > 将 `your_strong_random_secret_key` 替换为一个随机生成的强字符串。

    - **`data.json` 文件**: 打开此文件，并根据以下格式设置您的初始密码。
      ```json
      {
        "password": "admin",
        "notes": {}
      }
      ```
      > 这将设置默认登录密码为 `admin`。您可以按需修改。

5.  **启动应用**
    使用 uvicorn 启动应用服务器：
    ```bash
    uvicorn main:app --host 0.0.0.0 --port 8000
    ```

6.  **访问应用**
    打开浏览器，访问 `http://localhost:8000/notes` 即可开始使用。

## 📖 使用说明

1.  **访问**: 打开 `http://<your-host>:<port>/notes`。
2.  **登录**: 输入初始密码 `admin` 进行登录。
3.  **修改密码**: 登录后，建议立即通过 "修改密码" 功能设置一个新的、更安全的密码。
4.  **管理笔记**: 在仪表盘页面，您可以创建新笔记或管理现有笔记。

## 📁 项目结构

```
.
├── Dockerfile           # Docker 配置文件
├── main.py              # FastAPI 应用主文件
├── requirements.txt     # Python 依赖列表
├── data.json            # 数据存储文件
├── .env                 # 环境变量文件
├── static/              # 存放 CSS 和 JS
│   ├── css/
│   └── js/
├── templates/           # Jinja2 HTML 模板
│   ├── base.html
│   ├── login.html
│   └── ...
└── README.md            # 项目说明文件
```

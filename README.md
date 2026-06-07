# 不可移动文物管理系统

这是根据论文《基于 Django 框架的不可移动文物管理系统设计与实现》重建的 Django 项目。系统覆盖用户管理、文物信息管理、巡查记录、保护计划、保护工程、安全监测预警、统计分析、系统设置和操作日志等功能。

## 功能模块

- 用户管理：系统管理员、文物管理员、文物巡查员、普通用户。
- 文物信息：文物编号、名称、类别、保护级别、年代、地点、坐标、图片、视频、音频、文档。
- 文物巡查：巡查时间、外观情况、周边环境、问题描述、巡查照片、处理状态。
- 保护管理：保护计划、保护目标、保护措施、保护工程、施工单位、工程进度。
- 监测预警：温度、湿度、震动数据录入，自动计算风险等级。
- 统计分析：按文物类别、保护级别、风险等级生成 ECharts 图表。
- 系统设置：系统参数维护。
- 操作日志：记录新增、修改、删除、初始化等管理操作。

## 快速运行

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

访问：

```text
http://127.0.0.1:8000/
```

## 演示账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 系统管理员 | `admin` | `admin123` |
| 文物管理员 | `manager` | `manager123` |
| 文物巡查员 | `inspector` | `inspector123` |
| 普通用户 | `visitor` | `visitor123` |

## 项目结构

```text
immovable-heritage-system/
  config/                 # Django 项目配置
  heritage/               # 核心业务应用
  templates/              # 页面模板
  static/css/app.css      # 系统样式
  media/                  # 上传文件目录
  manage.py
  requirements.txt
```

## MySQL 配置说明

项目默认使用 SQLite，方便直接运行。如果需要改为 MySQL，可以在 `config/settings.py` 中调整 `DATABASES`：

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "heritage_db",
        "USER": "root",
        "PASSWORD": "your_password",
        "HOST": "127.0.0.1",
        "PORT": "3306",
    }
}
```

然后安装 MySQL 驱动并重新执行迁移。


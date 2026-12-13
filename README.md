<div align="center">

# NOVA

**个人 AI 助理系统**

![Python](https://img.shields.io/badge/Python-后端-3776AB?style=flat&logo=python&logoColor=white)
![Android](https://img.shields.io/badge/Android-客户端-3DDC84?style=flat&logo=android&logoColor=white)
![Caddy](https://img.shields.io/badge/Caddy-HTTPS-1F88C0?style=flat)
<br>
![AI API](https://img.shields.io/badge/AI%20API-接入-purple?style=flat)
![多平台](https://img.shields.io/badge/微信%20·%20QQ%20·%20抖音-信息分析-orange?style=flat)
![自动化](https://img.shields.io/badge/自动化-续火花等任务-red?style=flat)

</div>

接入 AI API 的私人助理：汇聚手机、微信、QQ、抖音等平台信息并做智能分析，
支持自动化任务（如抖音续火花）、节点管理与研究模块。
服务端 Python + Caddy HTTPS，Android 客户端采集与交互。

## 架构

- **服务端**：Python，SQLite 存储，Caddy 反向代理与自动 HTTPS
- **客户端**：Android 应用，信息采集与任务执行
- **模块**：节点（Nodes）、链接（Links）、研究（Research）、外观（Appearance）
- **发布流程**：分阶段 staging 发布与验收脚本，版本化升级与回滚备份

## 说明

个人项目，持续迭代中。服务器部署于阿里云 ECS。

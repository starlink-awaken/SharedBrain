---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 微信公众号 RSS 订阅方案汇总

## 核心观点

微信公众号本身不支持 RSS，但存在多种开源项目和第三方服务可以实现这一功能。本文汇总了目前可用的解决方案，包括自部署开源项目和付费服务。

## 开源解决方案

### 1. WeRSS
- **仓库**: https://github.com/rachelos/we-mp-rss
- **特点**: 用于订阅和管理微信公众号内容的工具，提供RSS订阅功能

### 2. WeChatOArss
- **仓库**: https://github.com/andrewlau012/WeChatOArss
- **特点**: 微信公众号RSS服务，长期稳定可用的自部署方案

### 3. Wechat2RSS
- **仓库**: https://github.com/ttttmr/Wechat2RSS
- **特点**: 免费版提供 300+ 公众号的 RSS

### 4. Wechat-Scholar
- **仓库**: https://github.com/osnsyc/Wechat-Scholar
- **文档**: https://osnsyc.top/posts/wechat-db-to-rss/
- **特点**: 基于本地数据库的微信公众号转RSS方案

### 5. zlzchat-rss
- **仓库**: https://github.com/565800105/zlzchat
- **特点**: 公众号快速订阅系统

### 6. RSSHub
- **仓库**: https://github.com/DIYgod/RSSHub
- **特点**: 支持微信公众号，但由于反爬限制，通常需要配合特定的"网关"或使用第三方提供的路由

### 7. WeWe RSS
- **仓库**: https://github.com/cooderl/wewe-rss
- **状态**: 2026年1月19日已归档，后续不再维护，目前还可用
- **历史**: 曾经是微信公众号RSS订阅首选方案

## 付费服务方案

### 1. 语鲸
- 提供微信公众号RSS订阅服务

### 2. 今天看啥
- **网址**: http://www.jintiankansha.me/
- **模式**: 收费服务

### 3. 瓦斯阅读
- **网址**: https://qnmlgb.tech/
- **模式**: 收费服务

### 4. SupSub
- **定位**: 高效获取高质量信息
- **模式**: 收费服务

## 免费替代方案

### 微信读书
- **方法**: 搜索需要订阅的公众号 → 在搜索结果的分类标签中"公众号"订阅
- **限制**:
  - 文章更新并非实时，通常比微信 App 慢几个小时到一天不等
  - 并非所有公众号都能在微信读书里搜索到
- **参考**: https://yeeach.com/2991/

## 技术挑战

1. **反爬限制**: 微信对爬虫有严格限制，需要不断更新反反爬策略
2. **维护成本**: 开源项目需要持续维护以应对微信的反爬机制更新
3. **稳定性**: 自部署方案需要考虑服务器稳定性和可用性
4. **法律合规**: 需要注意版权和数据使用的法律合规性

## 推荐方案

- **技术用户**: 选择 WeChatOArss 或 WeRSS 进行自部署
- **普通用户**: 使用微信读书免费方案或选择付费服务
- **已使用 RSSHub**: 继续使用并配合特定网关
- **需要稳定性**: 考虑付费服务以获得更好的稳定性保障

---
来源: https://zhuanlan.zhihu.com/p/2012810675609699554
提取时间: 2026-03-25

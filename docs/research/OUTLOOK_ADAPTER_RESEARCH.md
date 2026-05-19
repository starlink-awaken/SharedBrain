---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Outlook邮件适配器调研报告

## 项目信息
- **项目名称**: SharedBrain B-OS v4.0
- **调研日期**: 2026-04-03
- **调研目标**: Microsoft Graph API邮件功能及Outlook适配器实现方案

---

## 1. Microsoft Graph API调研

### 1.1 认证流程（OAuth2）

#### 端点信息
| 端点 | URL |
|------|-----|
| 授权端点 | `https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize` |
| Token端点 | `https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token` |
| Graph API基础 | `https://graph.microsoft.com/v1.0` |

#### 支持的租户类型
- `common` - 支持个人和工作/学校账户
- `organizations` - 仅工作/学校账户（Azure AD）
- `consumers` - 仅个人Microsoft账户
- `{tenant_id}` - 特定租户

#### 所需权限Scopes
| 权限 | 类型 | 说明 |
|------|------|------|
| `Mail.Read` | 委派/应用 | 读取用户邮件 |
| `Mail.ReadWrite` | 委派/应用 | 读写用户邮件 |
| `Mail.Send` | 委派/应用 | 发送邮件 |
| `offline_access` | 委派 | 获取刷新令牌 |
| `User.Read` | 委派 | 读取用户基本信息 |

#### 认证流程类型
1. **委派权限（Delegated）** - 代表用户操作
   - 使用场景：用户交互式应用
   - 推荐用于：桌面应用、移动应用、Web应用
   - 需要用户登录授权

2. **应用权限（Application）** - 作为应用程序操作
   - 使用场景：后台服务、守护进程
   - 需要管理员同意
   - 使用客户端凭证流程

#### Python实现（MSAL库）
```python
# 委派权限流程
import msal

app = msal.PublicClientApplication(
    client_id="YOUR_CLIENT_ID",
    authority="https://login.microsoftonline.com/common"
)

# 获取token
result = app.acquire_token_interactive(
    scopes=["Mail.Read", "Mail.Send", "offline_access"]
)

# 或使用设备码流程
flow = app.initiate_device_flow(scopes=["Mail.Read", "Mail.Send"])
result = app.acquire_token_by_device_flow(flow)
```

### 1.2 邮件获取API端点

#### 获取邮件列表
```
GET https://graph.microsoft.com/v1.0/me/messages
```

**查询参数：**
| 参数 | 说明 | 示例 |
|------|------|------|
| `$select` | 选择返回字段 | `$select=subject,from,receivedDateTime` |
| `$filter` | 过滤条件 | `$filter=isRead eq false` |
| `$orderby` | 排序 | `$orderby=receivedDateTime desc` |
| `$top` | 返回数量限制 | `$top=10` |
| `$skip` | 跳过数量 | `$skip=20` |

**常用过滤条件：**
- 未读邮件: `$filter=isRead eq false`
- 特定日期后: `$filter=receivedDateTime ge 2024-01-01T00:00:00Z`
- 来自特定发件人: `$filter=from/emailAddress/address eq 'sender@example.com'`
- 主题包含: `$filter=contains(subject,'keyword')`

#### 获取单封邮件
```
GET https://graph.microsoft.com/v1.0/me/messages/{message_id}
```

#### 获取邮件内容
```
GET https://graph.microsoft.com/v1.0/me/messages/{message_id}/$value
```

#### 获取附件
```
GET https://graph.microsoft.com/v1.0/me/messages/{message_id}/attachments
```

### 1.3 发送邮件API

#### 发送邮件端点
```
POST https://graph.microsoft.com/v1.0/me/sendMail
```

**请求体结构：**
```json
{
  "message": {
    "subject": "邮件主题",
    "body": {
      "contentType": "Text|HTML",
      "content": "邮件正文"
    },
    "toRecipients": [
      {
        "emailAddress": {
          "address": "recipient@example.com",
          "name": "收件人名称"
        }
      }
    ],
    "ccRecipients": [
      {
        "emailAddress": {
          "address": "cc@example.com"
        }
      }
    ],
    "bccRecipients": [...],
    "attachments": [
      {
        "@odata.type": "#microsoft.graph.fileAttachment",
        "name": "document.pdf",
        "contentType": "application/pdf",
        "contentBytes": "base64encodedcontent"
      }
    ],
    "importance": "low|normal|high"
  },
  "saveToSentItems": true
}
```

**响应：**
- 成功: `202 Accepted`（无响应体）
- 失败: 相应的HTTP错误码和错误详情

### 1.4 与Gmail API的差异

| 特性 | Gmail API | Microsoft Graph API |
|------|-----------|---------------------|
| **认证库** | google-auth-oauthlib | msal |
| **Token端点** | Google OAuth2 | Azure AD OAuth2 |
| **API格式** | Google API风格 | OData REST风格 |
| **邮件ID** | 字符串ID | 字符串ID |
| **批量获取** | batchHttp | $batch端点 |
| **搜索语法** | Gmail搜索查询 | OData $filter |
| **附件处理** | 单独获取 | 内联或单独获取 |
| **邮件线程** | threadId字段 | conversationId字段 |

#### 主要差异点
1. **认证方式**：Gmail使用Google OAuth2，Outlook使用Azure AD OAuth2
2. **查询语言**：Gmail使用专用搜索语法，Graph使用OData标准
3. **响应格式**：Gmail使用JSON但字段命名风格不同
4. **附件编码**：Gmail使用base64url，Graph使用标准base64
5. **批量操作**：Gmail支持批量HTTP，Graph使用$batch端点

---

## 2. 实现方案设计

### 2.1 架构决策

#### 方案选择：**复用现有MailTool架构 + 新增Graph API原生支持**

**理由：**
1. 现有MailTool已支持IMAP/SMTP协议的Outlook
2. Graph API提供更丰富的功能（更好的搜索、元数据）
3. 用户需要选择：IMAP（兼容性）vs Graph API（功能丰富）

#### 架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    MailTool (BaseTool)                      │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ GmailAdapter │  │ IMAPAdapter  │  │ OutlookAdapter   │  │
│  │  (OAuth2)    │  │ (IMAP/SMTP)  │  │  (Graph API)     │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 新增接口方法

#### OutlookAdapter核心方法
| 方法 | 功能 | Graph API端点 |
|------|------|---------------|
| `authenticate()` | OAuth2认证 | MSAL库 |
| `fetch_messages()` | 获取邮件列表 | GET /me/messages |
| `fetch_message()` | 获取单封邮件 | GET /me/messages/{id} |
| `send_message()` | 发送邮件 | POST /me/sendMail |
| `delete_message()` | 删除邮件 | DELETE /me/messages/{id} |
| `mark_read()` | 标记已读 | PATCH /me/messages/{id} |
| `search_messages()` | 搜索邮件 | GET /me/messages?$filter=... |
| `ping()` | 健康检查 | GET /me |

#### 扩展方法（Phase 2）
| 方法 | 功能 |
|------|------|
| `list_folders()` | 列出邮件文件夹 |
| `move_message()` | 移动邮件到文件夹 |
| `get_attachments()` | 获取邮件附件 |
| `reply_to_message()` | 回复邮件 |

### 2.3 认证凭证管理

#### 凭证存储方案
```python
# 配置文件: ~/.bos/outlook_credentials.json
{
  "client_id": "...",
  "tenant_id": "...",  # "common" for personal accounts
  "account_type": "delegated|application",
  "token_cache": {
    "access_token": "...",
    "refresh_token": "...",
    "expires_at": 1234567890
  }
}
```

#### 环境变量支持
```bash
# .env文件
OUTLOOK_CLIENT_ID=your_client_id
OUTLOOK_CLIENT_SECRET=your_client_secret  # 仅应用权限
OUTLOOK_TENANT_ID=common
OUTLOOK_ACCOUNT_TYPE=delegated
```

#### Token刷新策略
1. **自动刷新**：MSAL库自动处理token刷新
2. **缓存持久化**：使用MSAL的SerializableTokenCache
3. **过期检测**：提前5分钟刷新避免中断

---

## 3. 技术实现细节

### 3.1 依赖项
```
# requirements.txt 新增
msal>=1.24.0
requests>=2.31.0
```

### 3.2 错误处理策略

| 错误码 | 场景 | 处理策略 |
|--------|------|----------|
| 401 | Token过期 | 自动刷新并重试 |
| 403 | 权限不足 | 提示用户授权 |
| 404 | 邮件不存在 | 返回None |
| 429 | 速率限制 | 指数退避重试 |
| 503 | 服务不可用 | 延迟重试 |

### 3.3 数据映射

#### 邮件字段映射（Graph → 内部）
| Graph字段 | 内部字段 | 说明 |
|-----------|----------|------|
| id | email_id | 邮件唯一ID |
| subject | subject | 主题 |
| from/emailAddress/address | from_address | 发件人邮箱 |
| from/emailAddress/name | from_name | 发件人名称 |
| toRecipients | to_recipients | 收件人列表 |
| receivedDateTime | received_at | 接收时间 |
| isRead | is_read | 是否已读 |
| importance | priority | 重要性 |
| body/content | body | 邮件正文 |
| hasAttachments | has_attachments | 是否有附件 |

---

## 4. 实现计划

### Phase 1: 基础功能（当前）
- [x] 调研Microsoft Graph API
- [x] 设计适配器架构
- [ ] 实现OutlookAdapter类基础结构
- [ ] 实现OAuth2认证流程
- [ ] 实现fetch_messages()方法
- [ ] 实现send_message()方法
- [ ] 实现ping()健康检查

### Phase 2: 增强功能
- [ ] 实现搜索和过滤
- [ ] 实现邮件删除和标记
- [ ] 支持附件上传下载
- [ ] 支持HTML邮件
- [ ] 实现文件夹操作

### Phase 3: 集成优化
- [ ] 与MailTool集成
- [ ] FactGraph集成
- [ ] 速率限制处理
- [ ] 批量操作支持
- [ ] 完整单元测试

---

## 5. 风险评估

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| Azure AD配置复杂 | 高 | 提供详细配置文档 |
| 管理员同意要求 | 中 | 支持委派权限模式 |
| 速率限制 | 中 | 实现智能重试机制 |
| Token安全存储 | 高 | 使用系统密钥链 |

---

## 6. 参考资料

1. [Microsoft Graph Mail API文档](https://docs.microsoft.com/en-us/graph/api/resources/mail-api-overview)
2. [MSAL Python库文档](https://msal-python.readthedocs.io/)
3. [Azure AD OAuth2流程](https://docs.microsoft.com/en-us/azure/active-directory/develop/v2-oauth2-auth-code-flow)
4. [OData查询选项](https://docs.microsoft.com/en-us/graph/query-parameters)

---

## 附录：快速参考卡片

### 常用API调用
```bash
# 获取最近10封邮件
curl "https://graph.microsoft.com/v1.0/me/messages?$top=10&$orderby=receivedDateTime desc" \
  -H "Authorization: Bearer $TOKEN"

# 发送邮件
curl -X POST "https://graph.microsoft.com/v1.0/me/sendMail" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": {
      "subject": "Test",
      "body": {"contentType": "Text", "content": "Hello"},
      "toRecipients": [{"emailAddress": {"address": "to@example.com"}}]
    }
  }'
```

### 权限组合建议
| 场景 | 权限组合 |
|------|----------|
| 只读邮件 | `Mail.Read`, `User.Read` |
| 收发邮件 | `Mail.ReadWrite`, `Mail.Send`, `User.Read` |
| 后台服务 | `Mail.Read`, `Mail.Send` (应用权限) |

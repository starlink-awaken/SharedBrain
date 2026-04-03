/**
 * ThreadView - 邮件对话线程视图组件
 * 显示邮件往来对话，支持展开/折叠历史邮件，快速回复
 */

import React, { useState } from 'react';
import {
  Mail,
  ChevronDown,
  ChevronUp,
  Reply,
  Forward,
  MoreVertical,
  Paperclip,
  Send,
  Loader2,
  AlertCircle,
  User,
  Clock,
  CornerDownRight,
} from 'lucide-react';

interface EmailMessage {
  id: string;
  sender: string;
  senderEmail: string;
  recipient: string;
  subject: string;
  content: string;
  time: string;
  isMe: boolean;
  hasAttachment?: boolean;
  attachments?: { name: string; size: string }[];
}

interface ThreadViewProps {
  messages?: EmailMessage[];
  subject?: string;
  onReply?: (messageId: string, content: string) => Promise<void>;
  onForward?: (messageId: string) => void;
  onBack?: () => void;
  isLoading?: boolean;
  error?: string | null;
}

// 模拟邮件对话数据
const mockMessages: EmailMessage[] = [
  {
    id: '1',
    sender: '张三',
    senderEmail: 'zhangsan@company.com',
    recipient: '我',
    subject: '关于 Q2 项目进度的讨论',
    content: `你好，\n\n附件中是 Q2 项目的最新进度报告，请大家查阅并提出意见。我们目前的进度如下：\n\n1. 前端开发：80% 完成\n2. 后端 API：已完成\n3. 测试用例：60% 完成\n\n请在本周五前反馈意见。\n\n谢谢！`,
    time: '2024-04-01 09:30',
    isMe: false,
    hasAttachment: true,
    attachments: [
      { name: 'Q2项目进度报告.pdf', size: '2.4 MB' },
      { name: '测试计划.xlsx', size: '156 KB' },
    ],
  },
  {
    id: '2',
    sender: '我',
    senderEmail: 'me@company.com',
    recipient: '张三',
    subject: 'Re: 关于 Q2 项目进度的讨论',
    content: `收到，我会尽快查看进度报告并反馈意见。\n\n关于前端开发部分，我想确认一下移动端适配的进度如何？`,
    time: '2024-04-01 10:15',
    isMe: true,
  },
  {
    id: '3',
    sender: '张三',
    senderEmail: 'zhangsan@company.com',
    recipient: '我',
    subject: 'Re: 关于 Q2 项目进度的讨论',
    content: `移动端适配已经完成了 iOS 端，Android 端还在进行中，预计本周三完成。\n\n如有其他问题，欢迎随时沟通。`,
    time: '2024-04-01 11:00',
    isMe: false,
  },
];

export const ThreadView: React.FC<ThreadViewProps> = ({
  messages = mockMessages,
  subject,
  onReply,
  onForward,
  onBack,
  isLoading = false,
  error = null,
}) => {
  const [expandedMessages, setExpandedMessages] = useState<Set<string>>(() => 
    new Set([messages[messages.length - 1]?.id])
  );
  const [replyContent, setReplyContent] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [sendError, setSendError] = useState<string | null>(null);

  const toggleMessage = (id: string) => {
    setExpandedMessages(prev => {
      const newSet = new Set(prev);
      if (newSet.has(id)) {
        newSet.delete(id);
      } else {
        newSet.add(id);
      }
      return newSet;
    });
  };

  const expandAll = () => {
    setExpandedMessages(new Set(messages.map(m => m.id)));
  };

  const collapseAll = () => {
    setExpandedMessages(new Set([messages[messages.length - 1]?.id]));
  };

  const handleSendReply = async () => {
    if (!replyContent.trim()) return;
    
    setIsSending(true);
    setSendError(null);
    
    try {
      const lastMessage = messages[messages.length - 1];
      await onReply?.(lastMessage.id, replyContent);
      setReplyContent('');
    } catch (err) {
      setSendError(err instanceof Error ? err.message : '发送失败，请重试');
    } finally {
      setIsSending(false);
    }
  };

  if (isLoading) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-gray-400">
          <Loader2 className="w-8 h-8 animate-spin" />
          <span className="text-sm">加载邮件内容...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="flex flex-col items-center gap-3 text-red-500">
          <AlertCircle className="w-10 h-10" />
          <span className="text-sm">{error}</span>
          {onBack && (
            <button
              onClick={onBack}
              className="mt-2 px-4 py-2 text-sm bg-gray-100 hover:bg-gray-200 rounded-lg transition-colors"
            >
              返回
            </button>
          )}
        </div>
      </div>
    );
  }

  const currentSubject = subject || messages[0]?.subject || '无主题';
  const isAllExpanded = expandedMessages.size === messages.length;

  return (
    <div className="h-full flex flex-col bg-white dark:bg-gray-900">
      {/* 头部标题栏 */}
      <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100 dark:border-gray-800">
        <div className="flex items-center gap-3">
          {onBack && (
            <button
              onClick={onBack}
              className="p-2 -ml-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
            >
              <CornerDownRight className="w-5 h-5" />
            </button>
          )}
          <div>
            <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100 line-clamp-1">
              {currentSubject}
            </h2>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              共 {messages.length} 封邮件
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={isAllExpanded ? collapseAll : expandAll}
            className="px-3 py-1.5 text-sm text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
          >
            {isAllExpanded ? '全部折叠' : '全部展开'}
          </button>
          <button
            onClick={() => onForward?.(messages[messages.length - 1]?.id)}
            className="p-2 text-gray-500 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-lg transition-colors"
            title="转发"
          >
            <Forward className="w-5 h-5" />
          </button>
          <button
            className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
            title="更多操作"
          >
            <MoreVertical className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* 邮件对话列表 */}
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-3">
        {messages.map((message, index) => {
          const isExpanded = expandedMessages.has(message.id);
          const isLast = index === messages.length - 1;

          return (
            <div
              key={message.id}
              className={`
                rounded-xl border transition-all duration-200
                ${isLast 
                  ? 'bg-blue-50/30 dark:bg-blue-900/10 border-blue-100 dark:border-blue-800' 
                  : 'bg-white dark:bg-gray-800 border-gray-100 dark:border-gray-700'
                }
                ${isExpanded ? 'shadow-sm' : ''}
              `}
            >
              {/* 邮件头部 - 始终可见 */}
              <button
                onClick={() => toggleMessage(message.id)}
                className="w-full px-4 py-3 flex items-center gap-3 hover:bg-gray-50/50 dark:hover:bg-gray-700/50 rounded-xl transition-colors"
              >
                <div className={`
                  w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium
                  ${message.isMe 
                    ? 'bg-blue-100 dark:bg-blue-900 text-blue-600 dark:text-blue-300' 
                    : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300'
                  }
                `}>
                  {message.isMe ? '我' : message.sender[0]}
                </div>
                <div className="flex-1 text-left">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-gray-900 dark:text-gray-100">
                      {message.isMe ? '我' : message.sender}
                    </span>
                    <span className="text-xs text-gray-400">{message.senderEmail}</span>
                  </div>
                  <div className="flex items-center gap-2 text-xs text-gray-400">
                    <Clock className="w-3 h-3" />
                    <span>{message.time}</span>
                    {message.hasAttachment && (
                      <>
                        <span>·</span>
                        <Paperclip className="w-3 h-3" />
                        <span>{message.attachments?.length} 个附件</span>
                      </>
                    )}
                  </div>
                </div>
                {isExpanded ? (
                  <ChevronUp className="w-4 h-4 text-gray-400" />
                ) : (
                  <ChevronDown className="w-4 h-4 text-gray-400" />
                )}
              </button>

              {/* 邮件内容 - 展开时可见 */}
              {isExpanded && (
                <div className="px-4 pb-4">
                  <div className="pt-2 border-t border-gray-100 dark:border-gray-700">
                    {/* 收件人信息 */}
                    <div className="flex items-center gap-2 text-sm text-gray-500 dark:text-gray-400 mb-3">
                      <User className="w-4 h-4" />
                      <span>收件人: {message.recipient}</span>
                    </div>

                    {/* 邮件正文 */}
                    <div className="text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap leading-relaxed">
                      {message.content}
                    </div>

                    {/* 附件列表 */}
                    {message.hasAttachment && message.attachments && (
                      <div className="mt-4 space-y-2">
                        <div className="text-xs text-gray-500 dark:text-gray-400">附件:</div>
                        <div className="flex flex-wrap gap-2">
                          {message.attachments.map((file, i) => (
                            <button
                              key={i}
                              className="flex items-center gap-2 px-3 py-2 bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 dark:hover:bg-gray-600 rounded-lg text-sm transition-colors"
                            >
                              <Paperclip className="w-4 h-4 text-gray-400" />
                              <span className="text-gray-700 dark:text-gray-300">{file.name}</span>
                              <span className="text-xs text-gray-400">({file.size})</span>
                            </button>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* 快捷操作 */}
                    <div className="flex items-center gap-2 mt-4 pt-3 border-t border-gray-100 dark:border-gray-700">
                      <button
                        onClick={() => onReply?.(message.id, '')}
                        className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-lg transition-colors"
                      >
                        <Reply className="w-4 h-4" />
                        回复
                      </button>
                      <button
                        onClick={() => onForward?.(message.id)}
                        className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-gray-600 dark:text-gray-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 rounded-lg transition-colors"
                      >
                        <Forward className="w-4 h-4" />
                        转发
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* 快速回复框 */}
      <div className="border-t border-gray-100 dark:border-gray-800 p-4 bg-gray-50/50 dark:bg-gray-800/50">
        {sendError && (
          <div className="mb-3 flex items-center gap-2 text-sm text-red-600 bg-red-50 dark:bg-red-900/20 px-3 py-2 rounded-lg">
            <AlertCircle className="w-4 h-4" />
            {sendError}
          </div>
        )}
        <div className="flex items-end gap-3">
          <div className="flex-1">
            <textarea
              value={replyContent}
              onChange={(e) => setReplyContent(e.target.value)}
              placeholder="快速回复..."
              rows={3}
              className="w-full px-4 py-3 text-sm bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl
                         focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500
                         dark:text-gray-100 dark:placeholder-gray-500
                         resize-none transition-all"
              disabled={isSending}
            />
          </div>
          <button
            onClick={handleSendReply}
            disabled={!replyContent.trim() || isSending}
            className={`
              flex items-center gap-2 px-5 py-3 rounded-xl font-medium text-sm transition-all
              ${replyContent.trim() && !isSending
                ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-sm'
                : 'bg-gray-200 dark:bg-gray-700 text-gray-400 cursor-not-allowed'
              }
            `}
          >
            {isSending ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                发送中
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                发送
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default ThreadView;

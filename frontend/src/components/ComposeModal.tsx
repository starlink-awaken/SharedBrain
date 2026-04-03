/**
 * ComposeModal - 撰写邮件弹窗组件
 * 支持收件人、主题、正文输入，模板选择，发送功能
 */

import React, { useState, useRef, useEffect } from 'react';
import {
  X,
  Send,
  Loader2,
  Paperclip,
  AlertCircle,
  CheckCircle2,
  FileText,
  Sparkles,
  ChevronDown,
  User,
  AtSign,
  Plus,
  Trash2,
} from 'lucide-react';

interface EmailTemplate {
  id: string;
  name: string;
  subject: string;
  content: string;
  category: string;
}

interface Attachment {
  id: string;
  name: string;
  size: number;
  type: string;
}

interface ComposeModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSend: (data: {
    to: string[];
    cc: string[];
    bcc: string[];
    subject: string;
    content: string;
    attachments: Attachment[];
  }) => Promise<void>;
  replyTo?: {
    sender: string;
    subject: string;
    content: string;
  } | null;
  templates?: EmailTemplate[];
  isLoading?: boolean;
}

// 默认邮件模板
const defaultTemplates: EmailTemplate[] = [
  {
    id: '1',
    name: '会议邀请',
    category: '日程',
    subject: '邀请参加 {会议主题}',
    content: `您好，\n\n诚邀您参加将于 {时间} 举行的 {会议主题}。\n\n会议详情：\n- 时间：{时间}\n- 地点：{地点}\n- 议程：{议程}\n\n期待您的参与！`,
  },
  {
    id: '2',
    name: '项目进度汇报',
    category: '工作',
    subject: '{项目名称} 进度汇报 - {日期}',
    content: `各位好，\n\n以下是 {项目名称} 的最新进度汇报：\n\n【已完成】\n- {完成项1}\n- {完成项2}\n\n【进行中】\n- {进行项1}\n\n【下一步计划】\n- {计划项1}\n\n如有任何问题，欢迎随时沟通。`,
  },
  {
    id: '3',
    name: '请假申请',
    category: '行政',
    subject: '请假申请 - {姓名} {日期}',
    content: `您好，\n\n因 {请假原因}，需要申请 {请假类型}，具体时间为：\n\n开始时间：{开始时间}\n结束时间：{结束时间}\n共计：{天数} 天\n\n已安排好工作交接，请审批。\n\n谢谢！`,
  },
  {
    id: '4',
    name: '感谢信',
    category: '通用',
    subject: '感谢 {事项}',
    content: `您好，\n\n非常感谢您在 {事项} 中给予的帮助和支持。\n\n您的 {具体帮助} 对我很有帮助，让我能够顺利完成 {成果}。\n\n再次感谢！`,
  },
];

// 邮箱地址验证正则
const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export const ComposeModal: React.FC<ComposeModalProps> = ({
  isOpen,
  onClose,
  onSend,
  replyTo,
  templates = defaultTemplates,
  isLoading = false,
}) => {
  const [to, setTo] = useState<string[]>([]);
  const [cc, setCc] = useState<string[]>([]);
  const [bcc, setBcc] = useState<string[]>([]);
  const [subject, setSubject] = useState('');
  const [content, setContent] = useState('');
  const [attachments, setAttachments] = useState<Attachment[]>([]);
  
  const [showCc, setShowCc] = useState(false);
  const [showBcc, setShowBcc] = useState(false);
  const [showTemplates, setShowTemplates] = useState(false);
  
  const [currentInput, setCurrentInput] = useState({ to: '', cc: '', bcc: '' });
  const [error, setError] = useState<string | null>(null);
  const [isSending, setIsSending] = useState(false);
  const [sendSuccess, setSendSuccess] = useState(false);
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const modalRef = useRef<HTMLDivElement>(null);

  // 初始化回复数据
  useEffect(() => {
    if (replyTo && isOpen) {
      setTo([replyTo.sender]);
      setSubject(`Re: ${replyTo.subject}`);
      setContent(`\n\n----- 原始邮件 -----\n${replyTo.content}`);
    }
  }, [replyTo, isOpen]);

  // 重置表单
  const resetForm = () => {
    setTo([]);
    setCc([]);
    setBcc([]);
    setSubject('');
    setContent('');
    setAttachments([]);
    setShowCc(false);
    setShowBcc(false);
    setCurrentInput({ to: '', cc: '', bcc: '' });
    setError(null);
    setSendSuccess(false);
  };

  // 关闭弹窗
  const handleClose = () => {
    if (!isSending) {
      resetForm();
      onClose();
    }
  };

  // 处理键盘事件
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        handleClose();
      }
    };
    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [isOpen, isSending]);

  // 添加收件人
  const addRecipient = (type: 'to' | 'cc' | 'bcc', email: string) => {
    const trimmed = email.trim();
    if (!trimmed) return;
    
    if (!emailRegex.test(trimmed)) {
      setError(`邮箱地址格式不正确: ${trimmed}`);
      return;
    }

    const target = type === 'to' ? to : type === 'cc' ? cc : bcc;
    if (target.includes(trimmed)) {
      setError(`邮箱地址已存在: ${trimmed}`);
      return;
    }

    if (type === 'to') setTo([...to, trimmed]);
    else if (type === 'cc') setCc([...cc, trimmed]);
    else setBcc([...bcc, trimmed]);
    
    setCurrentInput({ ...currentInput, [type]: '' });
    setError(null);
  };

  // 移除收件人
  const removeRecipient = (type: 'to' | 'cc' | 'bcc', email: string) => {
    if (type === 'to') setTo(to.filter(e => e !== email));
    else if (type === 'cc') setCc(cc.filter(e => e !== email));
    else setBcc(bcc.filter(e => e !== email));
  };

  // 选择模板
  const selectTemplate = (template: EmailTemplate) => {
    setSubject(template.subject);
    setContent(template.content);
    setShowTemplates(false);
  };

  // 处理文件上传
  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files) return;

    const newAttachments: Attachment[] = Array.from(files).map(file => ({
      id: Math.random().toString(36).substr(2, 9),
      name: file.name,
      size: file.size,
      type: file.type,
    }));

    setAttachments([...attachments, ...newAttachments]);
  };

  // 移除附件
  const removeAttachment = (id: string) => {
    setAttachments(attachments.filter(a => a.id !== id));
  };

  // 格式化文件大小
  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  // 发送邮件
  const handleSend = async () => {
    if (to.length === 0) {
      setError('请至少添加一个收件人');
      return;
    }
    if (!subject.trim()) {
      setError('请输入邮件主题');
      return;
    }

    setIsSending(true);
    setError(null);

    try {
      await onSend({
        to,
        cc,
        bcc,
        subject: subject.trim(),
        content: content.trim(),
        attachments,
      });
      setSendSuccess(true);
      setTimeout(() => {
        handleClose();
      }, 1000);
    } catch (err) {
      setError(err instanceof Error ? err.message : '发送失败，请重试');
    } finally {
      setIsSending(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
      <div
        ref={modalRef}
        className="w-full max-w-3xl max-h-[90vh] bg-white dark:bg-gray-900 rounded-2xl shadow-2xl flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200"
      >
        {/* 头部 */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100 dark:border-gray-800">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-100 dark:bg-blue-900/30 rounded-xl">
              <Send className="w-5 h-5 text-blue-600 dark:text-blue-400" />
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                {replyTo ? '回复邮件' : '撰写邮件'}
              </h2>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                创建并发送新邮件
              </p>
            </div>
          </div>
          <button
            onClick={handleClose}
            disabled={isSending}
            className="p-2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors disabled:opacity-50"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* 错误提示 */}
        {error && (
          <div className="mx-6 mt-4 flex items-center gap-2 px-4 py-3 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded-xl text-sm">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            {error}
          </div>
        )}

        {/* 成功提示 */}
        {sendSuccess && (
          <div className="mx-6 mt-4 flex items-center gap-2 px-4 py-3 bg-green-50 dark:bg-green-900/20 text-green-600 dark:text-green-400 rounded-xl text-sm">
            <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
            邮件发送成功！
          </div>
        )}

        {/* 表单内容 */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {/* 收件人 */}
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <User className="w-4 h-4 text-gray-400" />
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">收件人</span>
              {!showCc && (
                <button
                  onClick={() => setShowCc(true)}
                  className="text-xs text-blue-600 hover:text-blue-700 dark:text-blue-400"
                >
                  抄送
                </button>
              )}
              {!showBcc && (
                <button
                  onClick={() => setShowBcc(true)}
                  className="text-xs text-blue-600 hover:text-blue-700 dark:text-blue-400"
                >
                  密送
                </button>
              )}
            </div>
            <div className="flex flex-wrap items-center gap-2 p-2 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl focus-within:ring-2 focus-within:ring-blue-500/20 focus-within:border-blue-500 transition-all">
              {to.map(email => (
                <span
                  key={email}
                  className="flex items-center gap-1 px-2 py-1 bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 text-sm rounded-lg"
                >
                  {email}
                  <button
                    onClick={() => removeRecipient('to', email)}
                    className="hover:text-blue-900 dark:hover:text-blue-100"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
              <input
                type="email"
                value={currentInput.to}
                onChange={(e) => setCurrentInput({ ...currentInput, to: e.target.value })}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    e.preventDefault();
                    addRecipient('to', currentInput.to);
                  }
                  if (e.key === 'Backspace' && !currentInput.to && to.length > 0) {
                    removeRecipient('to', to[to.length - 1]);
                  }
                }}
                placeholder={to.length === 0 ? '输入邮箱地址，按回车添加' : ''}
                className="flex-1 min-w-[200px] bg-transparent text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 focus:outline-none"
              />
            </div>
          </div>

          {/* 抄送 */}
          {showCc && (
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <AtSign className="w-4 h-4 text-gray-400" />
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">抄送</span>
                <button
                  onClick={() => { setShowCc(false); setCc([]); }}
                  className="text-xs text-gray-400 hover:text-gray-600"
                >
                  移除
                </button>
              </div>
              <div className="flex flex-wrap items-center gap-2 p-2 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl focus-within:ring-2 focus-within:ring-blue-500/20 focus-within:border-blue-500 transition-all">
                {cc.map(email => (
                  <span
                    key={email}
                    className="flex items-center gap-1 px-2 py-1 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-sm rounded-lg"
                  >
                    {email}
                    <button onClick={() => removeRecipient('cc', email)}>
                      <X className="w-3 h-3" />
                    </button>
                  </span>
                ))}
                <input
                  type="email"
                  value={currentInput.cc}
                  onChange={(e) => setCurrentInput({ ...currentInput, cc: e.target.value })}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addRecipient('cc', currentInput.cc);
                    }
                  }}
                  placeholder="添加抄送邮箱"
                  className="flex-1 min-w-[200px] bg-transparent text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 focus:outline-none"
                />
              </div>
            </div>
          )}

          {/* 密送 */}
          {showBcc && (
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <span className="text-xs text-gray-400 px-1">密</span>
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">密送</span>
                <button
                  onClick={() => { setShowBcc(false); setBcc([]); }}
                  className="text-xs text-gray-400 hover:text-gray-600"
                >
                  移除
                </button>
              </div>
              <div className="flex flex-wrap items-center gap-2 p-2 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl focus-within:ring-2 focus-within:ring-blue-500/20 focus-within:border-blue-500 transition-all">
                {bcc.map(email => (
                  <span
                    key={email}
                    className="flex items-center gap-1 px-2 py-1 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-sm rounded-lg"
                  >
                    {email}
                    <button onClick={() => removeRecipient('bcc', email)}>
                      <X className="w-3 h-3" />
                    </button>
                  </span>
                ))}
                <input
                  type="email"
                  value={currentInput.bcc}
                  onChange={(e) => setCurrentInput({ ...currentInput, bcc: e.target.value })}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addRecipient('bcc', currentInput.bcc);
                    }
                  }}
                  placeholder="添加密送邮箱"
                  className="flex-1 min-w-[200px] bg-transparent text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 focus:outline-none"
                />
              </div>
            </div>
          )}

          {/* 主题 */}
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <FileText className="w-4 h-4 text-gray-400" />
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">主题</span>
            </div>
            <div className="flex gap-2">
              <input
                type="text"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                placeholder="输入邮件主题"
                className="flex-1 px-4 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 transition-all"
              />
              <div className="relative">
                <button
                  onClick={() => setShowTemplates(!showTemplates)}
                  className="flex items-center gap-2 px-4 py-2.5 bg-gray-100 dark:bg-gray-800 hover:bg-gray-200 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-300 text-sm rounded-xl transition-colors"
                >
                  <Sparkles className="w-4 h-4" />
                  模板
                  <ChevronDown className={`w-4 h-4 transition-transform ${showTemplates ? 'rotate-180' : ''}`} />
                </button>
                {showTemplates && (
                  <div className="absolute right-0 top-full mt-2 w-72 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl shadow-xl z-10">
                    <div className="p-2">
                      {templates.map(template => (
                        <button
                          key={template.id}
                          onClick={() => selectTemplate(template)}
                          className="w-full text-left p-3 hover:bg-gray-50 dark:hover:bg-gray-700 rounded-lg transition-colors"
                        >
                          <div className="font-medium text-sm text-gray-900 dark:text-gray-100">{template.name}</div>
                          <div className="text-xs text-gray-400 mt-0.5">{template.category}</div>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* 正文 */}
          <div className="space-y-2">
            <textarea
              value={content}
              onChange={(e) => setContent(e.target.value)}
              placeholder="在此输入邮件正文..."
              rows={10}
              className="w-full px-4 py-3 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 resize-none transition-all"
            />
          </div>

          {/* 附件 */}
          {attachments.length > 0 && (
            <div className="space-y-2">
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">附件 ({attachments.length})</span>
              <div className="flex flex-wrap gap-2">
                {attachments.map(file => (
                  <div
                    key={file.id}
                    className="flex items-center gap-2 px-3 py-2 bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg"
                  >
                    <Paperclip className="w-4 h-4 text-gray-400" />
                    <span className="text-sm text-gray-700 dark:text-gray-300 max-w-[150px] truncate">{file.name}</span>
                    <span className="text-xs text-gray-400">({formatFileSize(file.size)})</span>
                    <button
                      onClick={() => removeAttachment(file.id)}
                      className="p-1 text-gray-400 hover:text-red-500 transition-colors"
                    >
                      <X className="w-3 h-3" />
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* 底部操作栏 */}
        <div className="flex items-center justify-between px-6 py-4 border-t border-gray-100 dark:border-gray-800 bg-gray-50/50 dark:bg-gray-800/50">
          <div className="flex items-center gap-2">
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileUpload}
              multiple
              className="hidden"
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={isSending}
              className="flex items-center gap-2 px-4 py-2 text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors disabled:opacity-50"
            >
              <Paperclip className="w-4 h-4" />
              <span className="text-sm">添加附件</span>
            </button>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={handleClose}
              disabled={isSending}
              className="px-5 py-2.5 text-sm font-medium text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-xl transition-colors disabled:opacity-50"
            >
              取消
            </button>
            <button
              onClick={handleSend}
              disabled={isSending || !subject.trim() || to.length === 0}
              className={`
                flex items-center gap-2 px-6 py-2.5 rounded-xl font-medium text-sm transition-all
                ${isSending || !subject.trim() || to.length === 0
                  ? 'bg-gray-200 dark:bg-gray-700 text-gray-400 cursor-not-allowed'
                  : 'bg-blue-600 text-white hover:bg-blue-700 shadow-sm hover:shadow'
                }
              `}
            >
              {isSending ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  发送中...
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
    </div>
  );
};

export default ComposeModal;

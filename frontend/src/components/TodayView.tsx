/**
 * TodayView - 今日邮件概览组件
 * 显示今日收到的邮件列表和优先级摘要
 */

import React from 'react';
import { Mail, Clock, Tag, AlertCircle, CheckCircle2 } from 'lucide-react';

interface Email {
  id: string;
  sender: string;
  subject: string;
  preview: string;
  time: string;
  priority: 'high' | 'medium' | 'low';
  category: string;
  isRead: boolean;
}

interface TodayViewProps {
  emails?: Email[];
  onEmailClick?: (email: Email) => void;
  onMarkRead?: (id: string) => void;
}

const priorityConfig = {
  high: { color: 'text-red-600', bg: 'bg-red-50', border: 'border-red-200', icon: AlertCircle },
  medium: { color: 'text-yellow-600', bg: 'bg-yellow-50', border: 'border-yellow-200', icon: Clock },
  low: { color: 'text-green-600', bg: 'bg-green-50', border: 'border-green-200', icon: CheckCircle2 },
};

const mockEmails: Email[] = [
  {
    id: '1',
    sender: '产品团队',
    subject: 'Q2 产品路线图评审会议',
    preview: '请大家 Review 附件中的 Q2 路线图，我们将于周三下午 3 点进行评审...',
    time: '10:30',
    priority: 'high',
    category: '工作',
    isRead: false,
  },
  {
    id: '2',
    sender: '阿里云',
    subject: '您的账户安全提醒',
    preview: '检测到您的账户在新设备上登录，如非本人操作请及时修改密码...',
    time: '09:15',
    priority: 'medium',
    category: '安全',
    isRead: true,
  },
  {
    id: '3',
    sender: 'GitHub',
    subject: '[GitHub] Security alert for your repository',
    preview: 'We found a potential security vulnerability in one of your dependencies...',
    time: '昨天',
    priority: 'high',
    category: '开发',
    isRead: false,
  },
  {
    id: '4',
    sender: 'HR 部门',
    subject: '本月团建活动通知',
    preview: '各位同事，本月团建定于本周六举行，地点在杭州西湖区...',
    time: '昨天',
    priority: 'low',
    category: '行政',
    isRead: true,
  },
];

export const TodayView: React.FC<TodayViewProps> = ({
  emails = mockEmails,
  onEmailClick,
  onMarkRead,
}) => {
  const unreadCount = emails.filter(e => !e.isRead).length;

  return (
    <div className="h-full flex flex-col">
      {/* 头部统计 */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-100 rounded-lg">
            <Mail className="w-5 h-5 text-blue-600" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-gray-900">今日邮件</h2>
            <p className="text-sm text-gray-500">
              {unreadCount > 0 ? `${unreadCount} 封未读` : '全部已读'}
            </p>
          </div>
        </div>
        <span className="text-sm text-gray-400">
          共 {emails.length} 封
        </span>
      </div>

      {/* 邮件列表 */}
      <div className="flex-1 overflow-y-auto space-y-3 pr-2">
        {emails.map((email) => {
          const priority = priorityConfig[email.priority];
          const PriorityIcon = priority.icon;
          
          return (
            <div
              key={email.id}
              onClick={() => onEmailClick?.(email)}
              className={`
                group relative p-4 rounded-xl border transition-all cursor-pointer
                ${email.isRead 
                  ? 'bg-white border-gray-100 hover:border-gray-200' 
                  : 'bg-blue-50/50 border-blue-100 hover:border-blue-200'
                }
              `}
            >
              <div className="flex items-start gap-3">
                {/* 优先级指示 */}
                <div className={`p-1.5 rounded-lg ${priority.bg} ${priority.color}`}>
                  <PriorityIcon className="w-4 h-4" />
                </div>
                
                {/* 内容 */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-medium text-gray-900 truncate">
                      {email.sender}
                    </span>
                    <span className="text-xs text-gray-400 flex-shrink-0">
                      {email.time}
                    </span>
                    {!email.isRead && (
                      <span className="w-2 h-2 bg-blue-500 rounded-full flex-shrink-0" />
                    )}
                  </div>
                  
                  <h3 className={`text-sm mb-1 truncate ${email.isRead ? 'text-gray-600' : 'text-gray-900 font-medium'}`}>
                    {email.subject}
                  </h3>
                  
                  <p className="text-xs text-gray-500 line-clamp-2">
                    {email.preview}
                  </p>
                  
                  {/* 标签 */}
                  <div className="flex items-center gap-2 mt-2">
                    <span className="inline-flex items-center gap-1 px-2 py-0.5 text-xs bg-gray-100 text-gray-600 rounded-full">
                      <Tag className="w-3 h-3" />
                      {email.category}
                    </span>
                  </div>
                </div>

                {/* 操作按钮 */}
                {!email.isRead && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onMarkRead?.(email.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-all"
                    title="标记为已读"
                  >
                    <CheckCircle2 className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default TodayView;

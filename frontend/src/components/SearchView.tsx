/**
 * SearchView - 全文搜索界面组件
 * 提供邮件搜索、过滤器、结果展示功能
 */

import React, { useState, useCallback, useEffect } from 'react';
import {
  Search,
  Filter,
  X,
  Calendar,
  User,
  Tag,
  Mail,
  ChevronDown,
  Clock,
  ArrowRight,
} from 'lucide-react';

interface SearchResult {
  id: string;
  sender: string;
  senderEmail: string;
  subject: string;
  preview: string;
  date: string;
  tags: string[];
  category: string;
  hasAttachment: boolean;
  relevance: number;
}

interface FilterState {
  sender: string;
  dateFrom: string;
  dateTo: string;
  tags: string[];
  category: string;
  hasAttachment: boolean | null;
}

interface SearchViewProps {
  onSearch?: (query: string, filters: FilterState) => void;
  onResultClick?: (result: SearchResult) => void;
}

// 模拟搜索结果数据
const mockResults: SearchResult[] = [
  {
    id: '1',
    sender: '张三',
    senderEmail: 'zhangsan@company.com',
    subject: '关于 Q2 项目进度的讨论',
    preview: '大家好，附件中是 Q2 项目的最新进度报告，请大家查阅并提出意见...',
    date: '2024-04-01',
    tags: ['项目', '重要'],
    category: '工作',
    hasAttachment: true,
    relevance: 0.95,
  },
  {
    id: '2',
    sender: '李四',
    senderEmail: 'lisi@company.com',
    subject: '明天下午 3 点会议提醒',
    preview: 'Reminder: 我们定于明天下午 3 点在会议室 A 进行产品评审...',
    date: '2024-03-31',
    tags: ['会议'],
    category: '日程',
    hasAttachment: false,
    relevance: 0.88,
  },
  {
    id: '3',
    sender: 'HR 部门',
    senderEmail: 'hr@company.com',
    subject: '入职培训资料分享',
    preview: '各位新同事，欢迎来到公司！附件中包含入职所需的各类文档...',
    date: '2024-03-28',
    tags: ['培训', '入职'],
    category: '行政',
    hasAttachment: true,
    relevance: 0.82,
  },
  {
    id: '4',
    sender: 'GitHub',
    senderEmail: 'noreply@github.com',
    subject: '[GitHub] Repository access request',
    preview: 'A user has requested access to your private repository...',
    date: '2024-03-25',
    tags: ['开发', '安全'],
    category: '开发',
    hasAttachment: false,
    relevance: 0.75,
  },
  {
    id: '5',
    sender: '王五',
    senderEmail: 'wangwu@company.com',
    subject: '发票报销申请 - 3月差旅',
    preview: '财务同事你好，附件是我的 3 月份差旅费用发票，请帮忙处理...',
    date: '2024-03-20',
    tags: ['报销', '财务'],
    category: '财务',
    hasAttachment: true,
    relevance: 0.71,
  },
];

const AVAILABLE_TAGS = ['重要', '项目', '会议', '开发', '财务', '行政', '培训', '入职', '报销'];
const CATEGORIES = ['全部', '工作', '日程', '行政', '开发', '财务', '其他'];

export const SearchView: React.FC<SearchViewProps> = ({
  onSearch,
  onResultClick,
}) => {
  const [query, setQuery] = useState('');
  const [isFilterOpen, setIsFilterOpen] = useState(false);
  const [results, setResults] = useState<SearchResult[]>(mockResults);
  const [isSearching, setIsSearching] = useState(false);
  
  const [filters, setFilters] = useState<FilterState>({
    sender: '',
    dateFrom: '',
    dateTo: '',
    tags: [],
    category: '全部',
    hasAttachment: null,
  });

  // 搜索防抖
  const performSearch = useCallback(
    (searchQuery: string, searchFilters: FilterState) => {
      setIsSearching(true);
      
      // 模拟 API 调用延迟
      setTimeout(() => {
        let filtered = mockResults;
        
        if (searchQuery) {
          const q = searchQuery.toLowerCase();
          filtered = filtered.filter(
            r =>
              r.subject.toLowerCase().includes(q) ||
              r.preview.toLowerCase().includes(q) ||
              r.sender.toLowerCase().includes(q)
          );
        }
        
        if (searchFilters.sender) {
          filtered = filtered.filter(r =>
            r.sender.toLowerCase().includes(searchFilters.sender.toLowerCase())
          );
        }
        
        if (searchFilters.category !== '全部') {
          filtered = filtered.filter(r => r.category === searchFilters.category);
        }
        
        if (searchFilters.tags.length > 0) {
          filtered = filtered.filter(r =>
            searchFilters.tags.some(tag => r.tags.includes(tag))
          );
        }
        
        if (searchFilters.hasAttachment !== null) {
          filtered = filtered.filter(
            r => r.hasAttachment === searchFilters.hasAttachment
          );
        }
        
        setResults(filtered);
        setIsSearching(false);
        onSearch?.(searchQuery, searchFilters);
      }, 300);
    },
    [onSearch]
  );

  useEffect(() => {
    performSearch(query, filters);
  }, [query, filters, performSearch]);

  const toggleTag = (tag: string) => {
    setFilters(prev => ({
      ...prev,
      tags: prev.tags.includes(tag)
        ? prev.tags.filter(t => t !== tag)
        : [...prev.tags, tag],
    }));
  };

  const clearFilters = () => {
    setFilters({
      sender: '',
      dateFrom: '',
      dateTo: '',
      tags: [],
      category: '全部',
      hasAttachment: null,
    });
    setQuery('');
  };

  const activeFiltersCount =
    (filters.sender ? 1 : 0) +
    (filters.dateFrom || filters.dateTo ? 1 : 0) +
    filters.tags.length +
    (filters.category !== '全部' ? 1 : 0) +
    (filters.hasAttachment !== null ? 1 : 0);

  return (
    <div className="h-full flex flex-col">
      {/* 搜索头部 */}
      <div className="mb-6 space-y-4">
        {/* 搜索框 */}
        <div className="relative">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="搜索邮件内容、发件人、主题..."
            className="w-full pl-12 pr-4 py-3 bg-white border border-gray-200 rounded-xl 
                       focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500
                       transition-all placeholder:text-gray-400"
          />
          {query && (
            <button
              onClick={() => setQuery('')}
              className="absolute right-4 top-1/2 -translate-y-1/2 p-1 text-gray-400 hover:text-gray-600"
            >
              <X className="w-4 h-4" />
            </button>
          )}
        </div>

        {/* 过滤器栏 */}
        <div className="flex items-center gap-3">
          <button
            onClick={() => setIsFilterOpen(!isFilterOpen)}
            className={`
              flex items-center gap-2 px-4 py-2 rounded-lg border transition-all
              ${isFilterOpen 
                ? 'bg-blue-50 border-blue-200 text-blue-700' 
                : 'bg-white border-gray-200 text-gray-700 hover:border-gray-300'
              }
            `}
          >
            <Filter className="w-4 h-4" />
            <span className="text-sm font-medium">筛选</span>
            {activeFiltersCount > 0 && (
              <span className="ml-1 px-1.5 py-0.5 text-xs bg-blue-500 text-white rounded-full">
                {activeFiltersCount}
              </span>
            )}
            <ChevronDown className={`w-4 h-4 transition-transform ${isFilterOpen ? 'rotate-180' : ''}`} />
          </button>

          {activeFiltersCount > 0 && (
            <button
              onClick={clearFilters}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              清除筛选
            </button>
          )}

          <span className="ml-auto text-sm text-gray-500">
            找到 <span className="font-medium text-gray-900">{results.length}</span> 封邮件
          </span>
        </div>

        {/* 过滤器面板 */}
        {isFilterOpen && (
          <div className="p-4 bg-gray-50 rounded-xl border border-gray-200 space-y-4 animate-in slide-in-from-top-2">
            {/* 发件人 */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
                  <User className="w-4 h-4" />
                  发件人
                </label>
                <input
                  type="text"
                  value={filters.sender}
                  onChange={(e) => setFilters(prev => ({ ...prev, sender: e.target.value }))}
                  placeholder="输入发件人名称或邮箱"
                  className="w-full px-3 py-2 text-sm bg-white border border-gray-200 rounded-lg 
                             focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500"
                />
              </div>

              {/* 日期范围 */}
              <div className="space-y-2">
                <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
                  <Calendar className="w-4 h-4" />
                  日期范围
                </label>
                <div className="flex items-center gap-2">
                  <input
                    type="date"
                    value={filters.dateFrom}
                    onChange={(e) => setFilters(prev => ({ ...prev, dateFrom: e.target.value }))}
                    className="flex-1 px-3 py-2 text-sm bg-white border border-gray-200 rounded-lg 
                               focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500"
                  />
                  <span className="text-gray-400">至</span>
                  <input
                    type="date"
                    value={filters.dateTo}
                    onChange={(e) => setFilters(prev => ({ ...prev, dateTo: e.target.value }))}
                    className="flex-1 px-3 py-2 text-sm bg-white border border-gray-200 rounded-lg 
                               focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500"
                  />
                </div>
              </div>
            </div>

            {/* 分类 */}
            <div className="space-y-2">
              <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
                <Mail className="w-4 h-4" />
                分类
              </label>
              <div className="flex flex-wrap gap-2">
                {CATEGORIES.map((cat) => (
                  <button
                    key={cat}
                    onClick={() => setFilters(prev => ({ ...prev, category: cat }))}
                    className={`
                      px-3 py-1.5 text-sm rounded-lg border transition-all
                      ${filters.category === cat
                        ? 'bg-blue-500 text-white border-blue-500'
                        : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                      }
                    `}
                  >
                    {cat}
                  </button>
                ))}
              </div>
            </div>

            {/* 标签 */}
            <div className="space-y-2">
              <label className="flex items-center gap-2 text-sm font-medium text-gray-700">
                <Tag className="w-4 h-4" />
                标签
              </label>
              <div className="flex flex-wrap gap-2">
                {AVAILABLE_TAGS.map((tag) => (
                  <button
                    key={tag}
                    onClick={() => toggleTag(tag)}
                    className={`
                      px-3 py-1.5 text-sm rounded-lg border transition-all
                      ${filters.tags.includes(tag)
                        ? 'bg-purple-50 text-purple-700 border-purple-200'
                        : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                      }
                    `}
                  >
                    {tag}
                  </button>
                ))}
              </div>
            </div>

            {/* 附件筛选 */}
            <div className="flex items-center gap-4">
              <span className="text-sm font-medium text-gray-700">附件：</span>
              <div className="flex gap-2">
                {[
                  { key: null, label: '全部' },
                  { key: true, label: '有附件' },
                  { key: false, label: '无附件' },
                ].map(({ key, label }) => (
                  <button
                    key={String(key)}
                    onClick={() => setFilters(prev => ({ ...prev, hasAttachment: key as boolean | null }))}
                    className={`
                      px-3 py-1.5 text-sm rounded-lg border transition-all
                      ${filters.hasAttachment === key
                        ? 'bg-blue-50 text-blue-700 border-blue-200'
                        : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                      }
                    `}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* 搜索结果列表 */}
      <div className="flex-1 overflow-y-auto pr-2">
        {isSearching ? (
          <div className="flex items-center justify-center h-32 text-gray-400">
            <div className="w-6 h-6 border-2 border-gray-300 border-t-blue-500 rounded-full animate-spin mr-2" />
            搜索中...
          </div>
        ) : results.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-32 text-gray-400">
            <Search className="w-12 h-12 mb-3 opacity-30" />
            <p>未找到匹配的邮件</p>
          </div>
        ) : (
          <div className="space-y-3">
            {results.map((result) => (
              <div
                key={result.id}
                onClick={() => onResultClick?.(result)}
                className="group p-4 bg-white border border-gray-100 rounded-xl 
                           hover:border-blue-200 hover:shadow-sm transition-all cursor-pointer"
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    {/* 头部信息 */}
                    <div className="flex items-center gap-2 mb-2">
                      <span className="font-medium text-gray-900">{result.sender}</span>
                      <span className="text-xs text-gray-400">{result.senderEmail}</span>
                      <span className="ml-auto text-xs text-gray-400 flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {result.date}
                      </span>
                    </div>

                    {/* 主题 */}
                    <h3 className="text-sm font-medium text-gray-900 mb-1 group-hover:text-blue-600 transition-colors">
                      {result.subject}
                      {result.hasAttachment && (
                        <span className="ml-2 text-gray-400">📎</span>
                      )}
                    </h3>

                    {/* 预览 */}
                    <p className="text-sm text-gray-500 line-clamp-2 mb-3">
                      {result.preview}
                    </p>

                    {/* 标签和分类 */}
                    <div className="flex items-center gap-2">
                      <span className="px-2 py-0.5 text-xs bg-blue-50 text-blue-600 rounded">
                        {result.category}
                      </span>
                      {result.tags.map((tag) => (
                        <span
                          key={tag}
                          className="px-2 py-0.5 text-xs bg-gray-100 text-gray-600 rounded"
                        >
                          {tag}
                        </span>
                      ))}
                      <span className="ml-auto text-xs text-gray-400">
                        相关度: {Math.round(result.relevance * 100)}%
                      </span>
                    </div>
                  </div>

                  {/* 箭头 */}
                  <ArrowRight className="w-5 h-5 text-gray-300 group-hover:text-blue-500 transition-colors flex-shrink-0 mt-1" />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default SearchView;

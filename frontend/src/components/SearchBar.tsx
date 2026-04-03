/**
 * SearchBar - 高级搜索组件
 * 提供全文搜索、筛选器、搜索历史、自动建议等功能
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import {
  Search,
  X,
  Filter,
  Clock,
  TrendingUp,
  Calendar,
  User,
  Tag,
  ChevronDown,
  Loader2,
  History,
  Trash2,
  Sparkles,
} from 'lucide-react';

interface SearchSuggestion {
  id: string;
  type: 'recent' | 'trending' | 'contact' | 'tag';
  value: string;
  count?: number;
}

interface FilterChip {
  id: string;
  type: 'sender' | 'date' | 'tag' | 'category';
  label: string;
  value: string;
}

interface SearchBarProps {
  onSearch?: (query: string, filters: FilterChip[]) => void;
  onFilterChange?: (filters: FilterChip[]) => void;
  suggestions?: SearchSuggestion[];
  searchHistory?: string[];
  isLoading?: boolean;
  placeholder?: string;
}

// 模拟搜索建议数据
const mockSuggestions: SearchSuggestion[] = [
  { id: '1', type: 'trending', value: '项目进度', count: 128 },
  { id: '2', type: 'trending', value: '会议邀请', count: 96 },
  { id: '3', type: 'trending', value: '报销申请', count: 72 },
  { id: '4', type: 'contact', value: '张三' },
  { id: '5', type: 'contact', value: '李四' },
  { id: '6', type: 'contact', value: 'HR部门' },
  { id: '7', type: 'tag', value: '重要' },
  { id: '8', type: 'tag', value: '紧急' },
  { id: '9', type: 'tag', value: '待回复' },
];

// 可用筛选选项
const FILTER_OPTIONS = {
  date: [
    { label: '今天', value: 'today' },
    { label: '昨天', value: 'yesterday' },
    { label: '本周', value: 'this_week' },
    { label: '本月', value: 'this_month' },
    { label: '最近3个月', value: 'last_3_months' },
    { label: '今年', value: 'this_year' },
  ],
  category: [
    { label: '工作', value: 'work' },
    { label: '个人', value: 'personal' },
    { label: '订阅', value: 'subscription' },
    { label: '推广', value: 'promotion' },
    { label: '社交', value: 'social' },
  ],
  tag: ['重要', '紧急', '待回复', '已归档', '星标', '草稿'],
};

export const SearchBar: React.FC<SearchBarProps> = ({
  onSearch,
  onFilterChange,
  suggestions = mockSuggestions,
  searchHistory = ['项目进度汇报', 'Q2 计划', '团队建设', '报销流程'],
  isLoading = false,
  placeholder = '搜索邮件、联系人、标签...',
}) => {
  const [query, setQuery] = useState('');
  const [isFocused, setIsFocused] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const [activeFilters, setActiveFilters] = useState<FilterChip[]>([]);
  const [recentSearches, setRecentSearches] = useState<string[]>(searchHistory);
  
  const inputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // 点击外部关闭下拉
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setIsFocused(false);
        setShowFilters(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // 防抖搜索
  const debouncedSearch = useCallback(
    (searchQuery: string, filters: FilterChip[]) => {
      onSearch?.(searchQuery, filters);
    },
    [onSearch]
  );

  useEffect(() => {
    const timer = setTimeout(() => {
      debouncedSearch(query, activeFilters);
    }, 300);
    return () => clearTimeout(timer);
  }, [query, activeFilters, debouncedSearch]);

  // 执行搜索
  const handleSearch = (searchQuery: string) => {
    setQuery(searchQuery);
    if (searchQuery.trim() && !recentSearches.includes(searchQuery)) {
      setRecentSearches(prev => [searchQuery, ...prev].slice(0, 10));
    }
    setIsFocused(false);
    inputRef.current?.blur();
  };

  // 添加筛选器
  const addFilter = (type: FilterChip['type'], label: string, value: string) => {
    const existingIndex = activeFilters.findIndex(f => f.type === type && f.value === value);
    if (existingIndex >= 0) return;

    const newFilter: FilterChip = {
      id: Math.random().toString(36).substr(2, 9),
      type,
      label,
      value,
    };
    const newFilters = [...activeFilters, newFilter];
    setActiveFilters(newFilters);
    onFilterChange?.(newFilters);
  };

  // 移除筛选器
  const removeFilter = (filterId: string) => {
    const newFilters = activeFilters.filter(f => f.id !== filterId);
    setActiveFilters(newFilters);
    onFilterChange?.(newFilters);
  };

  // 清除所有筛选器
  const clearAllFilters = () => {
    setActiveFilters([]);
    onFilterChange?.([]);
  };

  // 清除搜索历史
  const clearHistory = () => {
    setRecentSearches([]);
  };

  // 移除历史记录项
  const removeHistoryItem = (item: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setRecentSearches(prev => prev.filter(h => h !== item));
  };

  // 筛选建议
  const filteredSuggestions = query
    ? suggestions.filter(s =>
        s.value.toLowerCase().includes(query.toLowerCase())
      )
    : suggestions;

  // 获取建议图标
  const getSuggestionIcon = (type: SearchSuggestion['type']) => {
    switch (type) {
      case 'recent':
        return <History className="w-4 h-4 text-gray-400" />;
      case 'trending':
        return <TrendingUp className="w-4 h-4 text-orange-500" />;
      case 'contact':
        return <User className="w-4 h-4 text-blue-500" />;
      case 'tag':
        return <Tag className="w-4 h-4 text-purple-500" />;
      default:
        return <Search className="w-4 h-4 text-gray-400" />;
    }
  };

  return (
    <div ref={containerRef} className="relative w-full">
      {/* 搜索输入框 */}
      <div
        className={`
          relative flex items-center gap-2 px-4 py-3 
          bg-white dark:bg-gray-800 border rounded-xl
          transition-all duration-200
          ${isFocused || showFilters
            ? 'border-blue-500 ring-2 ring-blue-500/20' 
            : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
          }
        `}
      >
        {isLoading ? (
          <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
        ) : (
          <Search className="w-5 h-5 text-gray-400" />
        )}
        
        <input
          ref={inputRef}
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => setIsFocused(true)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') {
              handleSearch(query);
            }
          }}
          placeholder={placeholder}
          className="flex-1 bg-transparent text-sm text-gray-900 dark:text-gray-100 placeholder:text-gray-400 focus:outline-none"
        />

        {/* 清除按钮 */}
        {query && (
          <button
            onClick={() => {
              setQuery('');
              inputRef.current?.focus();
            }}
            className="p-1 text-gray-400 hover:text-gray-600 dark:hover:text-gray-200 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        )}

        {/* 分隔线 */}
        <div className="w-px h-6 bg-gray-200 dark:bg-gray-700" />

        {/* 筛选按钮 */}
        <button
          onClick={() => setShowFilters(!showFilters)}
          className={`
            flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-all
            ${showFilters || activeFilters.length > 0
              ? 'bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400'
              : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700'
            }
          `}
        >
          <Filter className="w-4 h-4" />
          筛选
          {activeFilters.length > 0 && (
            <span className="ml-1 px-1.5 py-0.5 text-xs bg-blue-500 text-white rounded-full">
              {activeFilters.length}
            </span>
          )}
          <ChevronDown className={`w-4 h-4 transition-transform ${showFilters ? 'rotate-180' : ''}`} />
        </button>
      </div>

      {/* 已选筛选标签 */}
      {activeFilters.length > 0 && (
        <div className="flex flex-wrap items-center gap-2 mt-3">
          {activeFilters.map(filter => (
            <span
              key={filter.id}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-sm bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 rounded-full"
            >
              <span className="text-xs text-blue-500 dark:text-blue-400 uppercase">{filter.type}</span>
              <span>{filter.label}</span>
              <button
                onClick={() => removeFilter(filter.id)}
                className="p-0.5 hover:bg-blue-100 dark:hover:bg-blue-800 rounded-full transition-colors"
              >
                <X className="w-3 h-3" />
              </button>
            </span>
          ))}
          <button
            onClick={clearAllFilters}
            className="text-xs text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 transition-colors"
          >
            清除全部
          </button>
        </div>
      )}

      {/* 搜索建议下拉 */}
      {isFocused && !showFilters && (
        <div className="absolute top-full left-0 right-0 mt-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl shadow-xl z-50 overflow-hidden">
          {/* 最近搜索 */}
          {recentSearches.length > 0 && !query && (
            <div className="p-3">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  最近搜索
                </span>
                <button
                  onClick={clearHistory}
                  className="flex items-center gap-1 text-xs text-gray-400 hover:text-red-500 transition-colors"
                >
                  <Trash2 className="w-3 h-3" />
                  清除
                </button>
              </div>
              <div className="flex flex-wrap gap-2">
                {recentSearches.map((item, index) => (
                  <button
                    key={index}
                    onClick={() => handleSearch(item)}
                    className="group flex items-center gap-1.5 px-3 py-1.5 text-sm bg-gray-50 dark:bg-gray-700/50 text-gray-700 dark:text-gray-300 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                  >
                    <Clock className="w-3.5 h-3.5 text-gray-400" />
                    {item}
                    <span
                      onClick={(e) => removeHistoryItem(item, e)}
                      className="opacity-0 group-hover:opacity-100 p-0.5 hover:bg-gray-200 dark:hover:bg-gray-600 rounded transition-all"
                    >
                      <X className="w-3 h-3" />
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* 搜索建议 */}
          {filteredSuggestions.length > 0 && (
            <div className="border-t border-gray-100 dark:border-gray-700">
              <div className="p-3">
                <span className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                  {query ? '搜索建议' : '热门搜索'}
                </span>
                <div className="mt-2 space-y-1">
                  {filteredSuggestions.slice(0, 6).map(suggestion => (
                    <button
                      key={suggestion.id}
                      onClick={() => handleSearch(suggestion.value)}
                      className="w-full flex items-center gap-3 px-3 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700/50 rounded-lg transition-colors text-left"
                    >
                      {getSuggestionIcon(suggestion.type)}
                      <span className="flex-1">{suggestion.value}</span>
                      {suggestion.count && (
                        <span className="text-xs text-gray-400">{suggestion.count} 封</span>
                      )}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* 空状态 */}
          {query && filteredSuggestions.length === 0 && (
            <div className="p-8 text-center">
              <Search className="w-10 h-10 mx-auto mb-3 text-gray-300 dark:text-gray-600" />
              <p className="text-sm text-gray-500 dark:text-gray-400">
                未找到 "{query}" 的相关建议
              </p>
              <p className="text-xs text-gray-400 mt-1">
                按回车键搜索
              </p>
            </div>
          )}
        </div>
      )}

      {/* 筛选器面板 */}
      {showFilters && (
        <div className="absolute top-full left-0 right-0 mt-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl shadow-xl z-50 overflow-hidden">
          <div className="p-4 space-y-4">
            {/* 日期筛选 */}
            <div>
              <div className="flex items-center gap-2 mb-3">
                <Calendar className="w-4 h-4 text-gray-400" />
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">日期范围</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {FILTER_OPTIONS.date.map(option => (
                  <button
                    key={option.value}
                    onClick={() => addFilter('date', option.label, option.value)}
                    className={`
                      px-3 py-1.5 text-sm rounded-lg border transition-all
                      ${activeFilters.some(f => f.type === 'date' && f.value === option.value)
                        ? 'bg-blue-50 dark:bg-blue-900/30 border-blue-200 dark:border-blue-700 text-blue-700 dark:text-blue-300'
                        : 'bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-gray-300 dark:hover:border-gray-600'
                      }
                    `}
                  >
                    {option.label}
                  </button>
                ))}
              </div>
            </div>

            {/* 分类筛选 */}
            <div className="border-t border-gray-100 dark:border-gray-700 pt-4">
              <div className="flex items-center gap-2 mb-3">
                <Sparkles className="w-4 h-4 text-gray-400" />
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">分类</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {FILTER_OPTIONS.category.map(option => (
                  <button
                    key={option.value}
                    onClick={() => addFilter('category', option.label, option.value)}
                    className={`
                      px-3 py-1.5 text-sm rounded-lg border transition-all
                      ${activeFilters.some(f => f.type === 'category' && f.value === option.value)
                        ? 'bg-purple-50 dark:bg-purple-900/30 border-purple-200 dark:border-purple-700 text-purple-700 dark:text-purple-300'
                        : 'bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-gray-300 dark:hover:border-gray-600'
                      }
                    `}
                  >
                    {option.label}
                  </button>
                ))}
              </div>
            </div>

            {/* 标签筛选 */}
            <div className="border-t border-gray-100 dark:border-gray-700 pt-4">
              <div className="flex items-center gap-2 mb-3">
                <Tag className="w-4 h-4 text-gray-400" />
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">标签</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {FILTER_OPTIONS.tag.map(tag => (
                  <button
                    key={tag}
                    onClick={() => addFilter('tag', tag, tag)}
                    className={`
                      px-3 py-1.5 text-sm rounded-lg border transition-all
                      ${activeFilters.some(f => f.type === 'tag' && f.value === tag)
                        ? 'bg-amber-50 dark:bg-amber-900/30 border-amber-200 dark:border-amber-700 text-amber-700 dark:text-amber-300'
                        : 'bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-gray-300 dark:hover:border-gray-600'
                      }
                    `}
                  >
                    {tag}
                  </button>
                ))}
              </div>
            </div>

            {/* 发件人快速选择 */}
            <div className="border-t border-gray-100 dark:border-gray-700 pt-4">
              <div className="flex items-center gap-2 mb-3">
                <User className="w-4 h-4 text-gray-400" />
                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">常用联系人</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {['张三', '李四', '王五', '产品团队', 'HR部门'].map(contact => (
                  <button
                    key={contact}
                    onClick={() => addFilter('sender', contact, contact)}
                    className={`
                      flex items-center gap-1.5 px-3 py-1.5 text-sm rounded-lg border transition-all
                      ${activeFilters.some(f => f.type === 'sender' && f.value === contact)
                        ? 'bg-green-50 dark:bg-green-900/30 border-green-200 dark:border-green-700 text-green-700 dark:text-green-300'
                        : 'bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700 text-gray-700 dark:text-gray-300 hover:border-gray-300 dark:hover:border-gray-600'
                      }
                    `}
                  >
                    <div className="w-5 h-5 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center text-xs">
                      {contact[0]}
                    </div>
                    {contact}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* 底部操作 */}
          <div className="flex items-center justify-between px-4 py-3 bg-gray-50 dark:bg-gray-800/50 border-t border-gray-100 dark:border-gray-700">
            <span className="text-sm text-gray-500 dark:text-gray-400">
              已选择 {activeFilters.length} 个筛选条件
            </span>
            <div className="flex items-center gap-2">
              <button
                onClick={clearAllFilters}
                className="px-4 py-2 text-sm text-gray-600 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-gray-700 rounded-lg transition-colors"
              >
                重置
              </button>
              <button
                onClick={() => setShowFilters(false)}
                className="px-4 py-2 text-sm bg-blue-600 text-white hover:bg-blue-700 rounded-lg transition-colors"
              >
                应用
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SearchBar;

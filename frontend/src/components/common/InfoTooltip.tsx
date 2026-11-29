import React, { useState } from 'react';
import { Info, HelpCircle, X } from 'lucide-react';

interface InfoTooltipProps {
  title: string;
  content: string;
  explanation?: string;
  learnMoreUrl?: string;
  size?: 'sm' | 'md';
}

export const InfoTooltip: React.FC<InfoTooltipProps> = ({
  title,
  content,
  explanation,
  learnMoreUrl,
  size = 'sm'
}) => {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="relative inline-flex items-center">
      <button
        type="button"
        onClick={(e) => {
          e.stopPropagation();
          setIsOpen(!isOpen);
        }}
        className="text-slate-400 hover:text-primary dark:text-slate-500 dark:hover:text-primary p-0.5 rounded transition-colors focus:outline-none"
        title={`Explain: ${title}`}
        aria-label={`Explain: ${title}`}
      >
        <HelpCircle className={size === 'sm' ? 'w-3.5 h-3.5' : 'w-4 h-4'} />
      </button>

      {isOpen && (
        <>
          {/* Backdrop to close when clicking outside */}
          <div
            className="fixed inset-0 z-40"
            onClick={(e) => {
              e.stopPropagation();
              setIsOpen(false);
            }}
          />

          {/* Explanation Popover Box */}
          <div className="absolute left-full bottom-0 ml-2 z-50 w-72 p-3.5 rounded-xl bg-[#111625] border border-[#1F263D] shadow-2xl text-left space-y-2 animate-in fade-in zoom-in-95">
            <div className="flex items-center justify-between border-b border-[#1F263D] pb-1.5">
              <span className="text-xs font-bold text-white flex items-center gap-1.5">
                <Info className="w-3.5 h-3.5 text-primary" />
                {title}
              </span>
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  setIsOpen(false);
                }}
                className="text-slate-400 hover:text-white transition-colors"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>

            <p className="text-xs text-slate-300 leading-relaxed font-sans">
              {content}
            </p>

            {explanation && (
              <div className="p-2 rounded bg-[#0D111D] border border-primary/30 text-[11px] text-[#a59bfb] leading-relaxed">
                <strong className="text-white">Analyst Takeaway:</strong> {explanation}
              </div>
            )}

            {learnMoreUrl && (
              <div className="pt-1 text-right">
                <a
                  href={learnMoreUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="text-[11px] text-cyan hover:underline font-medium"
                >
                  Documentation →
                </a>
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
};

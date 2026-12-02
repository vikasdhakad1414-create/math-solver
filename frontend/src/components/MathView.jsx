import React, { useMemo } from 'react';
import katex from 'katex';

export default function MathView({ math, block = false, className = '' }) {
  const html = useMemo(() => {
    if (!math) return '';
    try {
      // Clean string
      let cleanMath = String(math).trim();
      // Remove enclosing $ or $$ if present
      if (cleanMath.startsWith('$$') && cleanMath.endsWith('$$')) {
        cleanMath = cleanMath.slice(2, -2);
      } else if (cleanMath.startsWith('$') && cleanMath.endsWith('$')) {
        cleanMath = cleanMath.slice(1, -1);
      }

      return katex.renderToString(cleanMath, {
        displayMode: block,
        throwOnError: false,
      });
    } catch (e) {
      console.warn("KaTeX render error:", e);
      return `<code>${math}</code>`;
    }
  }, [math, block]);

  return (
    <span
      className={`inline-block select-text ${className}`}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}

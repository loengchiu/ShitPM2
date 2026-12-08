import { useEffect, useMemo, useRef } from 'react';
import * as echarts from 'echarts';
import { chartAxis, chartPalette } from '../../../theme/tokens.js';
import { EmptyState } from '../business.jsx';

export { chartAxis, chartPalette };

function safeSerialize(value) {
  try {
    return JSON.stringify(value, (_, item) => (typeof item === 'function' ? '__fn__' : item));
  } catch {
    return '';
  }
}

export function Chart({ option, height = 280, className = '', loading = false }) {
  const containerRef = useRef(null);
  const instanceRef = useRef(null);
  const signature = useMemo(() => safeSerialize(option), [option]);
  const stableOption = useMemo(() => option, [signature]);

  useEffect(() => {
    if (!containerRef.current || !stableOption) return undefined;
    if (!instanceRef.current) instanceRef.current = echarts.init(containerRef.current);
    instanceRef.current.setOption(stableOption, true);
    const onResize = () => instanceRef.current?.resize();
    window.addEventListener('resize', onResize);
    // 容器在页签隐藏/展示切换时尺寸变化不会触发 window resize，需观察自身容器尺寸。
    let observer = null;
    if (typeof ResizeObserver !== 'undefined') {
      observer = new ResizeObserver(() => instanceRef.current?.resize());
      observer.observe(containerRef.current);
    }
    return () => {
      window.removeEventListener('resize', onResize);
      observer?.disconnect();
    };
  }, [stableOption]);

  useEffect(
    () => () => {
      instanceRef.current?.dispose();
      instanceRef.current = null;
    },
    [],
  );

  if (!stableOption) {
    return (
      <div className={className} style={{ height }}>
        <EmptyState compact title="暂无图表数据" />
      </div>
    );
  }

  return (
    <div
      ref={containerRef}
      role="img"
      aria-label="图表"
      aria-busy={loading || undefined}
      className={className}
      style={{ width: '100%', height, opacity: loading ? 0.5 : 1 }}
    />
  );
}

export default Chart;

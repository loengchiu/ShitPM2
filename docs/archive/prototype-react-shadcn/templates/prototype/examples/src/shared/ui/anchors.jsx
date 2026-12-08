import { Children, cloneElement, isValidElement } from 'react';

export function extractNodeText(node) {
  if (node === null || node === undefined || typeof node === 'boolean') return '';
  if (typeof node === 'string' || typeof node === 'number') return String(node).trim();
  if (Array.isArray(node)) return node.map(extractNodeText).filter(Boolean).join('').trim();
  if (isValidElement(node)) return extractNodeText(node.props?.children);
  return '';
}

function isButtonElement(el) {
  if (!isValidElement(el)) return false;
  if (el.type === 'button') return true;
  const display = el.type?.displayName;
  return display === 'Button' || el.type?.name === 'Button' || el.type?.__isPrototypeButton === true;
}

export function injectOperationAnchors(nodes) {
  return Children.map(nodes, (child) => {
    if (!isValidElement(child)) return child;
    if (isButtonElement(child)) {
      if (child.props?.['data-ignore-anchor']) return child;
      const rawOp = child.props?.['data-operation'] ?? child.props?.operation ?? extractNodeText(child.props?.children);
      const opName = rawOp !== undefined && rawOp !== null ? String(rawOp).trim() : '';
      if (!opName) console.warn('[锚点] 按钮缺少 operation/文本，已输出空 data-operation');
      const nextProps = { 'data-operation': opName };
      if (child.props && 'operation' in child.props) nextProps.operation = undefined;
      return cloneElement(child, nextProps);
    }
    if (child.props && child.props.children) {
      return cloneElement(child, {}, injectOperationAnchors(child.props.children));
    }
    return child;
  });
}

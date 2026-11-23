import React from 'react';
import { Button } from 'antd';

export function extractNodeText(node) {
  if (node === null || node === undefined || typeof node === 'boolean') return '';
  if (typeof node === 'string' || typeof node === 'number') return String(node).trim();
  if (Array.isArray(node)) return node.map(extractNodeText).filter(Boolean).join('').trim();
  if (React.isValidElement(node)) return extractNodeText(node.props?.children);
  return '';
}

function isButtonElement(el) {
  return React.isValidElement(el) && (el.type === Button || el.type === 'button');
}

export function injectOperationAnchors(nodes) {
  return React.Children.map(nodes, (child) => {
    if (!React.isValidElement(child)) return child;
    if (isButtonElement(child)) {
      if (child.props?.['data-ignore-anchor']) return child;
      const rawOp =
        child.props?.['data-operation'] ??
        child.props?.operation ??
        extractNodeText(child.props?.children);
      const opName = rawOp !== undefined && rawOp !== null ? String(rawOp).trim() : '';
      if (!opName) {
        console.warn('[锚点] 按钮缺少 operation/文本，已输出空 data-operation');
      }
      const nextProps = { 'data-operation': opName };
      if ('operation' in (child.props || {})) {
        nextProps.operation = undefined;
      }
      return React.cloneElement(child, nextProps);
    }
    if (child.type && child.type.__protoAnchorOwner) {
      return child;
    }
    if (child.props && child.props.children) {
      return React.cloneElement(child, {}, injectOperationAnchors(child.props.children));
    }
    return child;
  });
}

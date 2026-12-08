// 本地模拟数据：生成业务原型时按 Design 字段替换，不接真实后端
export const bills = [
  { id: 'b-001', no: 'ZD-202611-001', merchant: '肯德基（东区店）', area: '松山湖服务区', period: '2026-10', amount: 18600, received: 18600, status: 'settled', updatedAt: '2026-11-28 16:20', owner: '黄晓琳' },
  { id: 'b-002', no: 'ZD-202611-002', merchant: '蜜雪冰城（北区店）', area: '松山湖服务区', period: '2026-10', amount: 9240, received: 0, status: 'pending', updatedAt: '2026-11-29 10:05', owner: '黄晓琳' },
  { id: 'b-003', no: 'ZD-202611-003', merchant: '顺丰驿站', area: '南宁东服务区', period: '2026-10', amount: 4320, received: 2000, status: 'confirmed', updatedAt: '2026-11-27 09:12', owner: '李国强' },
  { id: 'b-004', no: 'ZD-202611-004', merchant: '中石化加油站', area: '南宁东服务区', period: '2026-10', amount: 32800, received: 32800, status: 'settled', updatedAt: '2026-11-26 15:40', owner: '李国强' },
  { id: 'b-005', no: 'ZD-202611-005', merchant: '绝味鸭脖', area: '钦州服务区', period: '2026-10', amount: 5680, received: 0, status: 'draft', updatedAt: '2026-11-30 08:30', owner: '张敏' },
  { id: 'b-006', no: 'ZD-202611-006', merchant: '瑞幸咖啡', area: '钦州服务区', period: '2026-10', amount: 7600, received: 0, status: 'rejected', updatedAt: '2026-11-25 14:02', owner: '张敏' },
  { id: 'b-007', no: 'ZD-202611-007', merchant: '华莱士', area: '北海服务区', period: '2026-10', amount: 8120, received: 8120, status: 'settled', updatedAt: '2026-11-24 11:18', owner: '周立' },
  { id: 'b-008', no: 'ZD-202611-008', merchant: '服务区便利店', area: '北海服务区', period: '2026-10', amount: 12400, received: 6000, status: 'confirmed', updatedAt: '2026-11-23 17:55', owner: '周立' },
  { id: 'b-009', no: 'ZD-202611-009', merchant: '兰州拉面', area: '松山湖服务区', period: '2026-10', amount: 4980, received: 0, status: 'pending', updatedAt: '2026-11-29 08:41', owner: '黄晓琳' },
  { id: 'b-010', no: 'ZD-202611-010', merchant: '汽车快修中心', area: '南宁东服务区', period: '2026-10', amount: 15600, received: 15600, status: 'settled', updatedAt: '2026-11-22 10:30', owner: '李国强' },
  { id: 'b-011', no: 'ZD-202611-011', merchant: '茶百道', area: '松山湖服务区', period: '2026-10', amount: 6180, received: 0, status: 'pending', updatedAt: '2026-11-28 09:10', owner: '黄晓琳' },
  { id: 'b-012', no: 'ZD-202611-012', merchant: '正新鸡排', area: '北海服务区', period: '2026-10', amount: 3420, received: 0, status: 'draft', updatedAt: '2026-11-30 09:05', owner: '周立' },
];

export const billItems = [
  { id: 'i-1', name: '场地租金', basis: '营业面积 120㎡ × 68 元/㎡', amount: 8160 },
  { id: 'i-2', name: '营业额抽成', basis: '月营业额 62,400 元 × 12%', amount: 7488 },
  { id: 'i-3', name: '物业管理费', basis: '固定 1,200 元/月', amount: 1200 },
  { id: 'i-4', name: '垃圾清运费', basis: '固定 600 元/月', amount: 600 },
  { id: 'i-5', name: '电费分摊', basis: '实际用量 1,152 度 × 1.0 元', amount: 1152 },
];

export const billLogs = [
  { id: 'l-1', time: '2026-11-28 16:20', user: '李国强', action: '登记核销', note: '银行到账，流水号 6222****8831' },
  { id: 'l-2', time: '2026-11-27 09:05', user: '黄晓琳', action: '确认账单', note: '金额核对无误' },
  { id: 'l-3', time: '2026-11-26 18:12', user: '黄晓琳', action: '提交确认', note: '提交本期账单' },
  { id: 'l-4', time: '2026-11-26 10:00', user: '系统', action: '生成账单', note: '按计费规则生成' },
];

export const todos = [
  { id: 't-1', title: '待确认账单 3 笔', desc: '松山湖服务区 2026-10 账期', level: 'warning', path: '/bills' },
  { id: 't-2', title: '计费规则待启用 1 项', desc: '临时摊位计费规则', level: 'info', path: '/rules' },
  { id: 't-3', title: '已驳回账单需重新提交', desc: '瑞幸咖啡（钦州服务区）', level: 'danger', path: '/bills' },
];

export const trend = [
  { month: '6月', value: 62 },
  { month: '7月', value: 71 },
  { month: '8月', value: 68 },
  { month: '9月', value: 79 },
  { month: '10月', value: 86 },
  { month: '11月', value: 74 },
];

export const structures = [
  { id: 'o-1', no: 'CK-20261128-001', asset: '收费岗亭（东）', area: '松山湖服务区', keeper: '黄晓琳', outAt: '2026-11-28 09:20', state: '已出库' },
  { id: 'o-2', no: 'CK-20261127-014', asset: '智能道闸一体机', area: '松山湖服务区', keeper: '周立', outAt: '2026-11-27 14:40', state: '已出库' },
  { id: 'o-3', no: 'CK-20261127-009', asset: '监控摄像机（球机）', area: '南宁东服务区', keeper: '李国强', outAt: '2026-11-27 10:05', state: '已出库' },
  { id: 'o-4', no: 'CK-20261126-021', asset: '新能源充电桩 60kW', area: '钦州服务区', keeper: '张敏', outAt: '2026-11-26 16:30', state: '已出库' },
  { id: 'o-5', no: 'CK-20261126-006', asset: '广告灯箱（双面）', area: '北海服务区', keeper: '周立', outAt: '2026-11-26 09:15', state: '待归还' },
  { id: 'o-6', no: 'CK-20261125-031', asset: '污水提升泵', area: '南宁东服务区', keeper: '李国强', outAt: '2026-11-25 15:50', state: '已出库' },
];

export const assets = [
  { id: 'a-1', code: 'ZC-2026-0012', name: '收费岗亭（东）', type: '房屋建筑', area: '松山湖服务区', state: '在用', value: 186000 },
  { id: 'a-2', code: 'ZC-2026-0035', name: '智能道闸一体机', type: '机电设备', area: '松山湖服务区', state: '在用', value: 92000 },
  { id: 'a-3', code: 'ZC-2026-0041', name: '监控摄像机（球机）', type: '安防设备', area: '南宁东服务区', state: '维修中', value: 4800 },
  { id: 'a-4', code: 'ZC-2026-0058', name: '新能源充电桩 60kW', type: '机电设备', area: '钦州服务区', state: '在用', value: 128000 },
  { id: 'a-5', code: 'ZC-2026-0063', name: '广告灯箱（双面）', type: '经营设施', area: '北海服务区', state: '闲置', value: 15600 },
  { id: 'a-6', code: 'ZC-2026-0071', name: '污水提升泵', type: '机电设备', area: '南宁东服务区', state: '在用', value: 34000 },
];

export function formatMoney(value) {
  return Number(value || 0).toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export function findBill(id) {
  return bills.find((bill) => bill.id === id) || bills[0];
}

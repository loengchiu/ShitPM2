import { Alert, Button, Col, Form, Input, InputNumber, Radio, Row, Select, Switch } from 'antd';
import { ReloadOutlined, SaveOutlined } from '@ant-design/icons';
import { ActionBar, FormSection, PageFooter, useFeedback } from '../../shared/ui';

const DEFAULT_CONFIG = {
  billingCycle: '按自然月',
  dueDay: 25,
  lateFeeRate: 0.05,
  graceDays: 5,
  autoRemind: true,
  remindChannel: '短信与站内消息',
  invoiceRule: '按实际到账金额开具',
  ruleNotes: '所有服务区常规租金账单均按自然月结算，遇法定节假日顺延至下一工作日。',
};

export default function ConfigFormDemo() {
  const [form] = Form.useForm();
  const { message } = useFeedback();

  const handleSave = async () => {
    try {
      await form.validateFields();
    } catch {
      return;
    }
    message.success('计费规则配置已保存');
  };

  const handleReset = () => {
    form.resetFields();
    message.info('已恢复默认配置参数');
  };

  return (
    <>
      <Form form={form} layout="vertical" initialValues={DEFAULT_CONFIG}>
        <FormSection title="基础计费规则">
          <Alert
            type="info"
            showIcon
            title="设定各服务区常规账单的出账周期、应收截止日及滞纳金比例。"
            style={{ marginBottom: 16 }}
          />
          <Row gutter={24}>
            <Col xs={24} md={12}>
              <Form.Item label="出账周期" name="billingCycle" rules={[{ required: true, message: '请选择出账周期' }]}>
                <Select
                  style={{ width: 280 }}
                  options={['按自然月', '按自然季', '按年度'].map((v) => ({ value: v, label: v }))}
                />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="每月应收日" name="dueDay" rules={[{ required: true, message: '请输入应收日' }]}>
                <InputNumber min={1} max={28} suffix="日" style={{ width: 160 }} />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="日滞纳金比例" name="lateFeeRate">
                <InputNumber min={0} max={5} step={0.01} suffix="%" style={{ width: 160 }} />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="宽限天数" name="graceDays">
                <InputNumber min={0} max={30} suffix="天" style={{ width: 160 }} />
              </Form.Item>
            </Col>
          </Row>
        </FormSection>

        <FormSection title="催缴与开票策略">
          <Alert
            type="info"
            showIcon
            title="配置账单到期前的催缴通知渠道以及发票开具口径。"
            style={{ marginBottom: 16 }}
          />
          <Row gutter={24}>
            <Col xs={24} md={12}>
              <Form.Item label="启用到期催缴" name="autoRemind" valuePropName="checked">
                <Switch checkedChildren="开启" unCheckedChildren="关闭" />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="通知渠道" name="remindChannel">
                <Select
                  style={{ width: 280 }}
                  options={['短信与站内消息', '仅站内消息', '邮件与站内消息'].map((v) => ({
                    value: v,
                    label: v,
                  }))}
                />
              </Form.Item>
            </Col>
            <Col span={24}>
              <Form.Item label="开票口径" name="invoiceRule">
                <Radio.Group>
                  <Radio value="按实际到账金额开具">按实际到账金额开具</Radio>
                  <Radio value="按应收账单全额开具">按应收账单全额开具</Radio>
                </Radio.Group>
              </Form.Item>
            </Col>
            <Col span={24}>
              <Form.Item label="补充说明" name="ruleNotes">
                <Input.TextArea rows={3} placeholder="填写补充管理规定" />
              </Form.Item>
            </Col>
          </Row>
        </FormSection>
      </Form>

      <PageFooter />

      <ActionBar>
        <Button icon={<ReloadOutlined />} onClick={handleReset}>
          重置配置
        </Button>
        <Button type="primary" icon={<SaveOutlined />} onClick={handleSave}>
          保存配置
        </Button>
      </ActionBar>
    </>
  );
}

import { automationApi, locatorAgentApi } from '../api'

/** 在本机 USB 测试机上执行自动化项目，并回写运行记录。 */
export async function runProjectOnDevice(projectId) {
  const agentStatus = await locatorAgentApi.status()
  if (!agentStatus.connected) {
    throw new Error(
      agentStatus.message || '未检测到 USB 测试机，请先连接设备并运行 ./locator_agent/start.sh'
    )
  }

  const { data: run } = await automationApi.triggerProjectRun(projectId)
  await automationApi.updateRun(run.id, {
    status: 'running',
    result_message: `正在设备 ${agentStatus.serial} 上执行…`,
  })

  try {
    const execResult = await locatorAgentApi.executeRun({
      steps: run.steps_snapshot,
      step_logs: run.step_logs,
      run_id: run.id,
    })
    const updatePayload = {
      status: execResult.status,
      step_logs_json: JSON.stringify(execResult.step_logs || []),
      result_message: execResult.result_message || '',
      finished_at: new Date().toISOString(),
    }
    if (execResult.failure_screenshot_base64) {
      updatePayload.failure_screenshot = execResult.failure_screenshot_base64
      updatePayload.failure_step_index = execResult.failure_step_index || 0
    }
    const { data: updated } = await automationApi.updateRun(run.id, updatePayload)
    return updated
  } catch (err) {
    await automationApi
      .updateRun(run.id, {
        status: 'failed',
        result_message: err.message || '执行失败',
        finished_at: new Date().toISOString(),
      })
      .catch(() => {})
    throw err
  }
}

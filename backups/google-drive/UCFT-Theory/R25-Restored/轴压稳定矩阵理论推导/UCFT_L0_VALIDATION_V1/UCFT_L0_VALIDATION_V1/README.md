# UCFT Layer-0 Validation V1

这是一个与 `UCFT_L0_FULL_MATRIX_V3` 完全分离的只读验证工程。它不修改V3源代码，也不在V3目录内运行会写文件的审计脚本。

## 核心设计

1. **正式工程只读**：启动前要求Git工作树干净；全过程监测HEAD、Git状态和关键文件SHA-256。
2. **不使用普通checkout**：通过 `git archive <commit>` 从Git对象库提取提交原始字节，规避Windows `core.autocrlf` 和filemode问题。
3. **外部沙箱**：所有pytest、M2—M9审计和compileall仅在仓库外沙箱执行。
4. **绝对路径执行**：Python解释器、脚本、工作目录全部使用绝对路径；每条命令后立即复核正式工程。
5. **原始Git blob比较**：重放后按Git blob SHA-1比较全部受跟踪文件，区分逐字节一致与审计工件差异。
6. **失败保留现场**：沙箱、stdout、stderr、JSON和Markdown报告默认保留。

## Windows运行示例

```powershell
$Validator = "C:\\03SCI\\UCFT_L0_VALIDATION_V1"
$Formal = "C:\\03SCI\\UCFT_L0_FULL_MATRIX_V3"
$Python = "$Formal\\.venv\\Scripts\\python.exe"

& $Python "$Validator\\run_validator.py" `
  --project-root $Formal `
  --expected-head 4346560 `
  --runner-python $Python `
  --sandbox-parent "C:\\03SCI\\_V3_VERIFY_SANDBOX_V1" `
  --report-parent "C:\\03SCI\\_V3_VALIDATION_LOGS_V1"
```

验证器本身只使用Python标准库，因此无需pip安装，也不会改动正式工程的虚拟环境。`runner-python`提供NumPy、jsonschema和pytest等求解器既有依赖。验证器强制把 `PYTHONPATH` 指向Git归档沙箱中的 `src`，并通过导入路径守卫确认实际导入对象来自沙箱，而不是正式工程。

## 状态边界

该验证器只重放M0—M9既有测试和审计，不启动M10，不生成参数数据库，也不改变M9关于粗步长分支敏感性及缺陷趋零未闭合的记录。

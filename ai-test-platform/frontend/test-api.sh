#!/bin/bash
cd /Users/xiuquanyu/qoder-workspace/ai-quality/ai-test-platform/frontend

# 检查文件是否存在
if [ -f "src/api/modules/index.ts" ]; then
    echo "✓ module/index.ts exists"
    head -1 src/api/modules/index.ts
else
    echo "✗ module/index.ts NOT found"
fi

if [ -f "src/api/request.ts" ]; then
    echo "✓ request.ts exists"
else
    echo "✗ request.ts NOT found"
fi

# 重启服务
echo ""
echo "Restarting frontend server..."
npm run dev

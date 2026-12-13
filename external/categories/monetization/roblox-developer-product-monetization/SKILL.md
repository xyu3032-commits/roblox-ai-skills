---
name: roblox-developer-product-monetization
description: 当开发游戏产品并需要设置开发者商品时使用，用于实现有效的收益管理。
---

# Developer Product 定价与收据处理

## 触发条件
在 Roblox 上发布游戏，并希望通过开发者商品 (Developer Product) 实现虚拟物品的销售及收益管理。

## 操作步骤
1. **选择产品类型**
   - 输入：决定使用 Developer Product 还是 GamePass。
   - 输出：确认选择，记录决策理由（如只使用 Developer Product 是可选的口径示例）。

2. **设置开发者商品定价**
   - 输入：在 Roblox Studio 中，打开「Game Settings」，找到「Monetization」选项。
   - 输出：合理制定至少两个价格梯度（例：20、50、100 Roblox 代币）。

3. **创建 Developer Product**
   - 输入：访问 Roblox 的「Create」栏目，选择「Developer Products」并创建新的产品，输入产品名称和价格。
   - 输出：成功创建项目并记录产品 ID。

4. **添加购买逻辑**
   - 输入：在游戏中嵌入以下脚本逻辑：
     ```lua
     local productId = <YOUR_PRODUCT_ID>
     local MarketplaceService = game:GetService("MarketplaceService")

     MarketplaceService:PromptProductPurchase(player, productId)
     ```
   - 输出：确保操作成功，并在控制台查看无错误提示。

5. **实现 ProcessReceipt 函数**
   - 输入：在服务器脚本中添加以下函数处理收据：
     ```lua
     local function processReceipt(receiptInfo)
         -- 处理逻辑，需保证幂等性与防重复
         return Enum.ProductPurchaseDecision.PurchaseGranted
     end

     MarketplaceService.ProcessReceipt = processReceipt
     ```
   - 输出：确保脚本编译通过，无错误。

6. **测试购买功能**
   - 输入：上传游戏至 Roblox 测试版，真机购买 Developer Product。
   - 输出：验证真机购买后，ROBLOX 代币正确减少，并响应 ProcessReceipt。

7. **验证收据**
   - 输入：在开发者控制台中查看收据日志。
   - 输出：检查是否有新的购买记录，且数据准确。

8. **价格显示与真实化**
   - 输入：确认游戏内显示的价格与开发者商品实际价格一致，是否有误导性信息。
   - 输出：修正任何价格信息，使之真实化。

9. **处理退款与补发**
   - 输入：使用 Roblox 开发者控制台查询玩家的购买记录，并应对退款请求。
   - 输出：根据需要补发物品，并记录处理流程。

## Roblox 平台坑
- 参数设置：确保产品 ID 正确无误，若输入错误会导致购买失败。
- 收据一致性：ProcessReceipt 处理函数需唯一归一个服务处理，确保收据不重复处理。
- 测试环境：真机购买测试需在 Roblox 测试版进行，穿过防火墙的真实设备测试。

## 验证方法
1. **测试购买**
   - 设备场景步骤：在多个设备（如手机与电脑）上进行购买测试。
   - 标准检查：确保每次购买后，代币余额均正常减少，并且记录均无误。

2. **Refund Check**
   - 设备场景步骤：模拟用户申请退款，并测试补发流程。
   - 标准检查：确保退款处理及时且补发物品能正常到账。

3. **价格真实化验证**
   - 设备场景步骤：通过玩家反馈与控制台日志查看价格是否一致。
   - 标准检查：如发现差异，立即修复相关脚本信息。

---
name: roblox-developer-product-monetization
description: Used when developing a game and needing to set up Developer Products to achieve effective monetization management.
---

# Developer Product Pricing and Receipt Handling

## Trigger Conditions
Publishing a game on Roblox and wanting to implement virtual item sales and monetization management through Developer Products.

## Action Steps
1. **Select Product Type**
   - Input: Decide whether to use Developer Products or GamePasses.
   - Output: Confirm the choice and document the rationale (e.g., using only Developer Products as an optional sample standard).

2. **Set Developer Product Pricing**
   - Input: In Roblox Studio, open "Game Settings" and navigate to the "Monetization" section.
   - Output: Reasonably establish at least two price tiers (e.g., 20, 50, 100 Robux).

3. **Create Developer Product**
   - Input: Go to the "Create" section on Roblox, select "Developer Products", create a new product, and enter the product name and price.
   - Output: Successfully create the item and record the Product ID.

4. **Add Purchase Logic**
   - Input: Embed the following script logic in the game:
     ```lua
     local productId = <YOUR_PRODUCT_ID>
     local MarketplaceService = game:GetService("MarketplaceService")

     MarketplaceService:PromptProductPurchase(player, productId)
     ```
   - Output: Ensure the operation succeeds and verify in the console that there are no error messages.

5. **Implement the ProcessReceipt Function**
   - Input: Add the following function in a server script to process receipts:
     ```lua
     local function processReceipt(receiptInfo)
         -- Processing logic, must ensure idempotency and prevent duplicates
         return Enum.ProductPurchaseDecision.PurchaseGranted
     end

     MarketplaceService.ProcessReceipt = processReceipt
     ```
   - Output: Ensure the script compiles successfully with no errors.

6. **Test Purchase Functionality**
   - Input: Upload the game to a Roblox test place and purchase the Developer Product on a real device.
   - Output: Verify that after real-device purchase, Robux is correctly deducted and `ProcessReceipt` responds.

7. **Verify Receipts**
   - Input: View receipt logs in the Developer Console.
   - Output: Check whether there are new purchase records and that the data is accurate.

8. **Price Display and Accuracy Verification**
   - Input: Confirm whether the in-game displayed price matches the actual price of the Developer Product and check for misleading information.
   - Output: Correct any price information to ensure it is accurate.

9. **Handle Refunds and Item Re-issuance**
   - Input: Use the Roblox Developer Console to query players' purchase records and address refund requests.
   - Output: Re-issue items as needed and document the processing workflow.

## Roblox Platform Pitfalls
- Parameter Configuration: Ensure the Product ID is correct; an incorrect ID will cause purchase failures.
- Receipt Consistency: The `ProcessReceipt` handler function must be assigned to a single service to ensure receipts are not processed redundantly.
- Test Environment: Real-device purchase testing must be conducted in a Roblox test place using actual devices passing through firewalls.

## Verification Methods
1. **Purchase Testing**
   - Device Scenario Steps: Perform purchase tests across multiple devices (e.g., mobile phones and PCs).
   - Standard Checks: Ensure that after each purchase, the Robux balance is correctly deducted and all records are accurate.

2. **Refund Check**
   - Device Scenario Steps: Simulate a user requesting a refund and test the item re-issuance workflow.
   - Standard Checks: Ensure that refund handling is prompt and re-issued items arrive properly.

3. **Price Accuracy Verification**
   - Device Scenario Steps: Check whether prices are consistent through player feedback and console logs.
   - Standard Checks: If discrepancies are found, fix the relevant script information immediately.

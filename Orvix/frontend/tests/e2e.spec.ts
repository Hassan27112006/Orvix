import { test, expect } from '@playwright/test';
import path from 'path';
import fs from 'fs';

// Helper to create a dummy image for upload testing
const createDummyImage = () => {
  const filePath = path.join(__dirname, 'dummy-receipt.png');
  // 1x1 transparent PNG pixel
  const base64Data = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=";
  fs.writeFileSync(filePath, Buffer.from(base64Data, 'base64'));
  return filePath;
};

test.describe('End-to-End User Flow', () => {
  const uniqueEmail = `qa_test_${Date.now()}@example.com`;
  const password = 'Samneeb27@@';
  const dummyImage = createDummyImage();

  test.afterAll(() => {
    // Cleanup generated mock image
    if (fs.existsSync(dummyImage)) fs.unlinkSync(dummyImage);
  });

  test('1. Sign Up & Dashboard Routing', async ({ page }) => {
    await page.goto('/register');
    await page.fill('input[type="text"]', 'QA Tester');
    await page.fill('input[type="email"]', uniqueEmail);
    await page.fill('input[type="password"]', password);
    
    await page.click('button[type="submit"]');
    
    // Expect redirection to dashboard
    await expect(page).toHaveURL(/\/dashboard/);
    
    // Verify LocalStorage access token was captured
    const token = await page.evaluate(() => localStorage.getItem('access_token'));
    expect(token).toBeTruthy();
  });

  test('2. Logout functionality (clearing context)', async ({ page }) => {
    // Clear local storage and enforce logout behavior
    await page.goto('/dashboard');
    await page.evaluate(() => localStorage.clear());
    await page.reload();
    
    // The dashboard should bounce unauthorized users back to login
    await expect(page).toHaveURL(/\/login/);
  });

  test('3. Login - Failed Login', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', uniqueEmail);
    await page.fill('input[type="password"]', 'wrongpassword');
    await page.click('button[type="submit"]');
    
    // Expect error message to render
    const errorMsg = await page.locator('.text-red-400');
    await expect(errorMsg).toBeVisible();
  });

  test('4. Login - Successful Login', async ({ page }) => {
    await page.goto('/login');
    await page.fill('input[type="email"]', uniqueEmail);
    await page.fill('input[type="password"]', password);
    await page.click('button[type="submit"]');
    
    await expect(page).toHaveURL(/\/dashboard/);
  });

  test('5. Submit Manual Payment', async ({ page }) => {
    // Re-auth
    await page.goto('/login');
    await page.fill('input[type="email"]', uniqueEmail);
    await page.fill('input[type="password"]', password);
    await page.click('button[type="submit"]');
    await page.waitForURL(/\/dashboard/);

    // Proceed to payments manually (Since the UI may or may not link to it currently)
    await page.goto('/payments');
    
    // Switch to Easypaisa
    await page.getByRole('button', { name: /Easypaisa/i }).click();

    // Fill transaction ID
    await page.fill('input[type="text"]', 'TEST-TID-9999');

    // Upload receipt
    await page.setInputFiles('input[type="file"]', dummyImage);
    
    // Wait for the UI notification of successful upload
    await expect(page.getByText('Image Uploaded Successfully!')).toBeVisible({ timeout: 10000 });

    // Submit for Verification
    await page.click('button[type="submit"]:has-text("Submit for Verification")');
    
    // Wait for Success Screen validation 
    await expect(page.getByText('Payment Submitted')).toBeVisible();
  });

});

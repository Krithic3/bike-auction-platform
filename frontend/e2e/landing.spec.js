import { test, expect } from '@playwright/test'

test.describe('Landing Page', () => {
  test('should display hero section', async ({ page }) => {
    await page.goto('/')
    await expect(page.getByRole('heading', { name: /Bid on Premium/i })).toBeVisible()
    await expect(page.getByRole('link', { name: /Browse Auctions/i })).toBeVisible()
  })

  test('should navigate to login', async ({ page }) => {
    await page.goto('/')
    await page.getByRole('link', { name: /Sign In/i }).first().click()
    await expect(page).toHaveURL(/login/)
    await expect(page.getByRole('heading', { name: /Welcome back/i })).toBeVisible()
  })

  test('should navigate to register', async ({ page }) => {
    await page.goto('/')
    await page.getByRole('link', { name: /Get Started/i }).first().click()
    await expect(page).toHaveURL(/register/)
  })
})

test.describe('Authentication', () => {
  test('should show login form', async ({ page }) => {
    await page.goto('/login')
    await expect(page.getByLabel('Email')).toBeVisible()
    await expect(page.getByLabel('Password')).toBeVisible()
    await expect(page.getByRole('button', { name: /Sign In/i })).toBeVisible()
  })

  test('should show register form', async ({ page }) => {
    await page.goto('/register')
    await expect(page.getByLabel('Username')).toBeVisible()
    await expect(page.getByLabel('Email')).toBeVisible()
    await expect(page.getByRole('button', { name: /Create Account/i })).toBeVisible()
  })

  test('should show forgot password page', async ({ page }) => {
    await page.goto('/forgot-password')
    await expect(page.getByRole('heading', { name: /Forgot Password/i })).toBeVisible()
  })
})

test.describe('Auctions', () => {
  test('should display auctions page', async ({ page }) => {
    await page.goto('/auctions')
    await expect(page.getByRole('heading', { name: /Motorcycle Auctions/i })).toBeVisible()
  })
})

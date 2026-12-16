// 截图验证页脚品牌区改版
const { chromium } = require('playwright-core')

;(async () => {
  const b = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  })
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } })
  await p.goto('http://127.0.0.1:5199/', { waitUntil: 'networkidle' })
  await p.waitForTimeout(1500)
  const el = await p.$('.footer-logo')
  if (el) {
    const box = await el.boundingBox()
    await p.screenshot({
      path: 'G:/EMT/.cache/shots/footer-logo.png',
      clip: { x: Math.max(0, box.x - 20), y: Math.max(0, box.y - 20), width: 640, height: box.height + 40 }
    })
    console.log('shot footer-logo.png')
  } else {
    console.log('footer-logo not found')
  }
  await b.close()
})().catch((e) => {
  console.error(e.message)
  process.exit(1)
})
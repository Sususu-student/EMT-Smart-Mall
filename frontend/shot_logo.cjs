// 截图验证 logo 改版：首页顶栏 + 登录页品牌区 + 后台侧栏
const { chromium } = require('playwright-core')

const shots = [
  { url: 'http://127.0.0.1:5199/', sel: '.brand', out: 'logo-home.png' },
  { url: 'http://127.0.0.1:5199/login', sel: '.auth-brand', out: 'logo-login.png' }
]

;(async () => {
  const b = await chromium.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'
  })
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } })
  for (const s of shots) {
    await p.goto(s.url, { waitUntil: 'networkidle' })
    await p.waitForTimeout(1600)
    const el = await p.$(s.sel)
    if (!el) {
      console.log('missing', s.sel)
      continue
    }
    await el.screenshot({ path: 'G:/EMT/.cache/shots/' + s.out })
    console.log('shot', s.out)
  }
  // 整页顶部区域，看顶栏整体
  await p.goto('http://127.0.0.1:5199/', { waitUntil: 'networkidle' })
  await p.waitForTimeout(1200)
  await p.screenshot({ path: 'G:/EMT/.cache/shots/logo-page.png', clip: { x: 0, y: 0, width: 1440, height: 420 } })
  console.log('shot logo-page.png')
  await b.close()
})().catch((e) => {
  console.error(e.message)
  process.exit(1)
})
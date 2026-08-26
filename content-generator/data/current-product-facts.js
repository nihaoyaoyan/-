/*
 * 生成器运行时产品事实源。
 * 内容依据：.trae/documents/product-prompts.md
 * 修改产品事实时，先更新 product-prompts.md，再同步本文件；生成器不得自行补造数字。
 */
window.XHS_PRODUCT_FACTS = {
  "虾仁": {
    productName: "虾仁",
    category: "冷冻虾仁",
    origin: "青岛/日照",
    defaultSpecId: "shrimp-5-bags-69",
    specs: [
      { id: "shrimp-5-bags-69", label: "独立小包装（5袋）", netWeight: "100g×5袋", price: 69, unitPrice: 13.8, meals: 5 },
      { id: "shrimp-10-bags-128", label: "独立小包装（10袋）", netWeight: "100g×10袋", price: 128, unitPrice: 12.8, meals: 10 }
    ],
    sellingPoints: ["0保水剂", "0添加剂", "0包冰", "手工剥壳去虾线", "单只8-10cm大虾仁", "急冻锁鲜，解冻后不缩水"],
    audiences: ["减脂人群", "健身人群", "宝妈/宝宝辅食", "厨房小白", "独居/一人食"],
    scenes: ["减脂餐", "健身餐", "宝宝辅食", "快手炒菜", "海鲜粥", "虾仁滑蛋"],
    logistics: ["顺丰包邮", "48小时内发货", "坏单包赔"],
    source: ".trae/documents/product-prompts.md",
    sourceVersion: "2025-05-31"
  },
  "轮切三文鱼（冷冻）": {
    productName: "智利轮切三文鱼",
    category: "冷冻三文鱼排",
    origin: "智利",
    defaultSpecId: "salmon-slices-500g-68",
    specs: [
      { id: "salmon-slices-500g-68", label: "轮切中段（2片）", netWeight: "500g", price: 68, unitPrice: 34 },
      { id: "salmon-slices-1000g-118", label: "轮切中段（4片）", netWeight: "1000g", price: 118, unitPrice: 29.5 }
    ],
    sellingPoints: ["去骨去刺去皮", "精修处理", "轮切中段", "厚度均匀", "富含Omega-3鱼油"],
    audiences: ["健身/增肌人群", "带娃家庭/宝宝辅食", "厨房小白", "品质中产"],
    scenes: ["香煎三文鱼", "三文鱼炒饭", "健身餐备餐", "宝宝辅食"],
    logistics: ["顺丰包邮", "干冰+冰袋保鲜", "坏单包赔"],
    source: ".trae/documents/product-prompts.md",
    sourceVersion: "2025-05-31"
  },
  "冰鲜三文鱼": {
    productName: "冰鲜三文鱼",
    category: "冰鲜三文鱼",
    origin: "待核验",
    defaultSpecId: null,
    specs: [],
    sellingPoints: [],
    audiences: [],
    scenes: [],
    logistics: [],
    source: ".trae/documents/product-prompts.md",
    sourceVersion: "待核验",
    status: "blocked_until_facts_confirmed"
  },
  "三文鱼墩墩": {
    productName: "三文鱼墩墩",
    category: "冷藏即食三文鱼小方",
    origin: "挪威",
    species: "大西洋鲑鱼",
    defaultSpecId: "salmon-dun-150g-489",
    specs: [
      { id: "salmon-dun-150g-489", label: "150g/盒", netWeight: "150g/盒", price: 48.9, unitPrice: 48.9 }
    ],
    sellingPoints: ["一人食", "小包装", "油脂香气柔和突出", "腥感低", "肉质紧实弹润", "入口软嫩", "可生食"],
    audiences: ["独居/一人食", "学生党", "日料爱好者", "厨房小白", "都市白领"],
    scenes: ["一人食", "三文鱼刺身", "牛油果三文鱼", "日料摆盘", "开学晚餐"],
    logistics: ["顺丰发货", "坏单包赔"],
    rawConsumption: {
      allowed: true,
      basis: "用户提供：GB 10136",
      verificationNote: "发布前须确保包装、检测或商品页材料对应本品"
    },
    storage: "冷藏保存",
    shelfLife: "5天",
    source: ".trae/documents/product-prompts.md",
    sourceVersion: "2026-08-25"
  },
  "盐田虾": {
    productName: "盐田虾",
    category: "冷冻整虾（活虾速冻）",
    origin: "盐田",
    defaultSpecId: "saltfield-2-jin-79",
    specs: [
      { id: "saltfield-2-jin-79", label: "两斤装", netWeight: "2斤", price: 79, unitPrice: 39.5 },
      { id: "saltfield-3-jin-99", label: "三斤装", netWeight: "3斤", price: 99, unitPrice: 33 }
    ],
    sellingPoints: ["有机认证", "无抗认证", "全检合格", "人放天养", "活虾速冻，锁鲜不缩水", "自带鲜甜，肉质紧实"],
    audiences: ["孕妈妈", "宝妈/宝宝辅食", "带娃家庭", "追求食材安全的品质家庭"],
    scenes: ["孕期安心加餐", "宝宝辅食", "白灼虾", "清蒸虾", "家庭日常做菜"],
    logistics: ["顺丰包邮", "48小时内发货", "坏单包赔"],
    source: ".trae/documents/product-prompts.md",
    sourceVersion: "2026-08-25"
  }
};

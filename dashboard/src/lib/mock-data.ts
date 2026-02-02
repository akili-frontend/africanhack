// Mock SMS Conversations Data
export interface SMSMessage {
    id: string
    direction: "inbound" | "outbound"
    from: string
    to: string
    message: string
    timestamp: string
    status: "delivered" | "pending" | "failed"
    type: "chat" | "order" | "marketing" | "notification"
}

export interface SMSConversation {
    id: string
    customerPhone: string
    customerName: string
    lastMessage: string
    lastMessageTime: string
    unreadCount: number
    messages: SMSMessage[]
}

export interface Order {
    id: string
    customerName: string
    customerPhone: string
    items: { name: string; quantity: number; price: number }[]
    total: number
    status: "pending" | "confirmed" | "processing" | "shipped" | "delivered" | "cancelled"
    paymentMethod: "mpesa" | "tigopesa" | "airtelmoney" | "halopesa"
    paymentStatus: "pending" | "paid" | "failed"
    createdAt: string
    updatedAt: string
}

export interface BulkSMSCampaign {
    id: string
    name: string
    message: string
    recipients: number
    sent: number
    delivered: number
    failed: number
    status: "draft" | "scheduled" | "sending" | "completed" | "failed"
    scheduledAt?: string
    createdAt: string
}

export interface SMSAnalytics {
    totalSent: number
    totalReceived: number
    deliveryRate: number
    responseRate: number
    avgResponseTime: string
    topKeywords: { keyword: string; count: number }[]
    messagesByHour: { hour: string; sent: number; received: number }[]
    messagesByDay: { day: string; sent: number; received: number }[]
}

// Mock Data
export const mockConversations: SMSConversation[] = [
    {
        id: "conv-001",
        customerPhone: "+255712345678",
        customerName: "Amina Hassan",
        lastMessage: "Thank you! My order arrived safely.",
        lastMessageTime: "2026-01-31T10:30:00Z",
        unreadCount: 0,
        messages: [
            {
                id: "msg-001",
                direction: "inbound",
                from: "+255712345678",
                to: "15629",
                message: "BUY 101",
                timestamp: "2026-01-31T09:00:00Z",
                status: "delivered",
                type: "order"
            },
            {
                id: "msg-002",
                direction: "outbound",
                from: "15629",
                to: "+255712345678",
                message: "Karibu! You ordered Maharage Safi (1kg) for TZS 3,500. Reply PAY to confirm.",
                timestamp: "2026-01-31T09:00:15Z",
                status: "delivered",
                type: "order"
            },
            {
                id: "msg-003",
                direction: "inbound",
                from: "+255712345678",
                to: "15629",
                message: "PAY",
                timestamp: "2026-01-31T09:01:00Z",
                status: "delivered",
                type: "order"
            },
            {
                id: "msg-004",
                direction: "outbound",
                from: "15629",
                to: "+255712345678",
                message: "Asante! Order #ORD-2026-0131 confirmed. Pay via M-Pesa to 123456. We will deliver within 24hrs.",
                timestamp: "2026-01-31T09:01:30Z",
                status: "delivered",
                type: "order"
            },
            {
                id: "msg-005",
                direction: "inbound",
                from: "+255712345678",
                to: "15629",
                message: "Thank you! My order arrived safely.",
                timestamp: "2026-01-31T10:30:00Z",
                status: "delivered",
                type: "chat"
            }
        ]
    },
    {
        id: "conv-002",
        customerPhone: "+255754321098",
        customerName: "Joseph Mwamba",
        lastMessage: "What products do you have?",
        lastMessageTime: "2026-01-31T11:15:00Z",
        unreadCount: 1,
        messages: [
            {
                id: "msg-006",
                direction: "inbound",
                from: "+255754321098",
                to: "15629",
                message: "MENU",
                timestamp: "2026-01-31T11:10:00Z",
                status: "delivered",
                type: "chat"
            },
            {
                id: "msg-007",
                direction: "outbound",
                from: "15629",
                to: "+255754321098",
                message: "Karibu Serengeti Roots! Reply: 1-Vyakula 2-Electronics 3-Nguo 4-Nyumba. Or BUY [code] to order.",
                timestamp: "2026-01-31T11:10:15Z",
                status: "delivered",
                type: "chat"
            },
            {
                id: "msg-008",
                direction: "inbound",
                from: "+255754321098",
                to: "15629",
                message: "What products do you have?",
                timestamp: "2026-01-31T11:15:00Z",
                status: "delivered",
                type: "chat"
            }
        ]
    },
    {
        id: "conv-003",
        customerPhone: "+255789012345",
        customerName: "Grace Kimaro",
        lastMessage: "TRACK ORD-2026-0130",
        lastMessageTime: "2026-01-31T08:45:00Z",
        unreadCount: 0,
        messages: [
            {
                id: "msg-009",
                direction: "inbound",
                from: "+255789012345",
                to: "15629",
                message: "TRACK ORD-2026-0130",
                timestamp: "2026-01-31T08:45:00Z",
                status: "delivered",
                type: "order"
            },
            {
                id: "msg-010",
                direction: "outbound",
                from: "15629",
                to: "+255789012345",
                message: "Order #ORD-2026-0130: Status SHIPPED 🚚. Expected delivery today by 5PM. Driver: +255700111222",
                timestamp: "2026-01-31T08:45:20Z",
                status: "delivered",
                type: "order"
            }
        ]
    },
    {
        id: "conv-004",
        customerPhone: "+255765432109",
        customerName: "Emmanuel Shirima",
        lastMessage: "I want to buy rice and sugar",
        lastMessageTime: "2026-01-31T12:00:00Z",
        unreadCount: 2,
        messages: [
            {
                id: "msg-011",
                direction: "inbound",
                from: "+255765432109",
                to: "15629",
                message: "I want to buy rice and sugar",
                timestamp: "2026-01-31T12:00:00Z",
                status: "delivered",
                type: "chat"
            }
        ]
    },
    {
        id: "conv-005",
        customerPhone: "+255722334455",
        customerName: "Fatuma Ally",
        lastMessage: "Asante sana! Great service 👍",
        lastMessageTime: "2026-01-30T16:20:00Z",
        unreadCount: 0,
        messages: [
            {
                id: "msg-012",
                direction: "outbound",
                from: "15629",
                to: "+255722334455",
                message: "Your order has been delivered! Thank you for shopping with Serengeti Roots. Rate us 1-5!",
                timestamp: "2026-01-30T16:00:00Z",
                status: "delivered",
                type: "notification"
            },
            {
                id: "msg-013",
                direction: "inbound",
                from: "+255722334455",
                to: "15629",
                message: "Asante sana! Great service 👍",
                timestamp: "2026-01-30T16:20:00Z",
                status: "delivered",
                type: "chat"
            }
        ]
    }
]

export const mockOrders: Order[] = [
    {
        id: "ORD-2026-0131",
        customerName: "Amina Hassan",
        customerPhone: "+255712345678",
        items: [
            { name: "Maharage Safi (1kg)", quantity: 2, price: 3500 },
            { name: "Mchele wa Mbeya (5kg)", quantity: 1, price: 18000 }
        ],
        total: 25000,
        status: "confirmed",
        paymentMethod: "mpesa",
        paymentStatus: "paid",
        createdAt: "2026-01-31T09:01:30Z",
        updatedAt: "2026-01-31T09:15:00Z"
    },
    {
        id: "ORD-2026-0130",
        customerName: "Grace Kimaro",
        customerPhone: "+255789012345",
        items: [
            { name: "Samsung Galaxy A14", quantity: 1, price: 450000 },
            { name: "Phone Case", quantity: 1, price: 15000 }
        ],
        total: 465000,
        status: "shipped",
        paymentMethod: "mpesa",
        paymentStatus: "paid",
        createdAt: "2026-01-30T14:30:00Z",
        updatedAt: "2026-01-31T08:00:00Z"
    },
    {
        id: "ORD-2026-0129",
        customerName: "Fatuma Ally",
        customerPhone: "+255722334455",
        items: [
            { name: "Vitenge Set", quantity: 2, price: 25000 },
            { name: "Khanga", quantity: 3, price: 8000 }
        ],
        total: 74000,
        status: "delivered",
        paymentMethod: "tigopesa",
        paymentStatus: "paid",
        createdAt: "2026-01-29T10:00:00Z",
        updatedAt: "2026-01-30T16:00:00Z"
    },
    {
        id: "ORD-2026-0128",
        customerName: "Peter Mushi",
        customerPhone: "+255733445566",
        items: [
            { name: "Sukari (1kg)", quantity: 5, price: 3200 }
        ],
        total: 16000,
        status: "pending",
        paymentMethod: "airtelmoney",
        paymentStatus: "pending",
        createdAt: "2026-01-31T11:30:00Z",
        updatedAt: "2026-01-31T11:30:00Z"
    },
    {
        id: "ORD-2026-0127",
        customerName: "Sarah Mwakalinga",
        customerPhone: "+255744556677",
        items: [
            { name: "Blender", quantity: 1, price: 85000 },
            { name: "Kettle Electric", quantity: 1, price: 45000 }
        ],
        total: 130000,
        status: "processing",
        paymentMethod: "mpesa",
        paymentStatus: "paid",
        createdAt: "2026-01-31T07:45:00Z",
        updatedAt: "2026-01-31T10:00:00Z"
    }
]

export const mockCampaigns: BulkSMSCampaign[] = [
    {
        id: "camp-001",
        name: "January Sale - 20% Off Electronics",
        message: "🎉 MEGA SALE! Get 20% off all electronics this January at Serengeti Roots. Reply BUY to order. T&C apply.",
        recipients: 5000,
        sent: 5000,
        delivered: 4850,
        failed: 150,
        status: "completed",
        createdAt: "2026-01-15T08:00:00Z"
    },
    {
        id: "camp-002",
        name: "New Arrivals - Fashion Week",
        message: "👗 NEW IN! Fresh Vitenge & Khanga collections just arrived. Visit Serengeti Roots or reply FASHION for catalog.",
        recipients: 3500,
        sent: 3500,
        delivered: 3400,
        failed: 100,
        status: "completed",
        createdAt: "2026-01-22T10:00:00Z"
    },
    {
        id: "camp-003",
        name: "Weekend Food Deals",
        message: "🍚 WEEKEND SPECIAL! Rice 5kg at TZS 17,000 (was 18,500). Sugar 1kg at TZS 3,000. Limited stock!",
        recipients: 8000,
        sent: 2500,
        delivered: 2400,
        failed: 100,
        status: "sending",
        scheduledAt: "2026-01-31T14:00:00Z",
        createdAt: "2026-01-31T06:00:00Z"
    },
    {
        id: "camp-004",
        name: "Valentine's Day Promo",
        message: "💕 Valentine's Special! Gift sets from TZS 25,000. Free delivery in Dar. Reply LOVE for catalog.",
        recipients: 10000,
        sent: 0,
        delivered: 0,
        failed: 0,
        status: "scheduled",
        scheduledAt: "2026-02-10T09:00:00Z",
        createdAt: "2026-01-30T15:00:00Z"
    }
]

export const mockAnalytics: SMSAnalytics = {
    totalSent: 45230,
    totalReceived: 12450,
    deliveryRate: 97.2,
    responseRate: 34.5,
    avgResponseTime: "2.3 mins",
    topKeywords: [
        { keyword: "BUY", count: 3240 },
        { keyword: "TRACK", count: 2180 },
        { keyword: "MENU", count: 1890 },
        { keyword: "PAY", count: 1560 },
        { keyword: "HELP", count: 890 }
    ],
    messagesByHour: [
        { hour: "6AM", sent: 120, received: 45 },
        { hour: "8AM", sent: 580, received: 230 },
        { hour: "10AM", sent: 890, received: 340 },
        { hour: "12PM", sent: 1200, received: 520 },
        { hour: "2PM", sent: 980, received: 380 },
        { hour: "4PM", sent: 1100, received: 450 },
        { hour: "6PM", sent: 1350, received: 580 },
        { hour: "8PM", sent: 750, received: 290 },
        { hour: "10PM", sent: 320, received: 110 }
    ],
    messagesByDay: [
        { day: "Mon", sent: 6500, received: 1800 },
        { day: "Tue", sent: 6200, received: 1650 },
        { day: "Wed", sent: 6800, received: 1920 },
        { day: "Thu", sent: 6100, received: 1580 },
        { day: "Fri", sent: 7200, received: 2100 },
        { day: "Sat", sent: 7800, received: 2200 },
        { day: "Sun", sent: 4630, received: 1200 }
    ]
}

export const customerGroups = [
    { id: "all", name: "All Customers", count: 15420 },
    { id: "active", name: "Active (Last 30 days)", count: 8340 },
    { id: "new", name: "New Customers", count: 1250 },
    { id: "vip", name: "VIP Customers", count: 420 },
    { id: "food", name: "Food Buyers", count: 5680 },
    { id: "electronics", name: "Electronics Buyers", count: 2340 },
    { id: "fashion", name: "Fashion Buyers", count: 3890 },
    { id: "inactive", name: "Inactive (>60 days)", count: 4230 }
]

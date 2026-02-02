"use client"

import { Button } from "@/components/ui/button"
import { Separator } from "@/components/ui/separator"
import { cn } from "@/lib/utils"
import {
    BarChart3,
    Home,
    MessageSquare,
    Package,
    Send,
    ShoppingCart
} from "lucide-react"
import Link from "next/link"
import { usePathname } from "next/navigation"

const sidebarNavItems = [
    {
        title: "Dashboard",
        href: "/",
        icon: Home,
    },
    {
        title: "Products",
        href: "/products",
        icon: Package,
    },
    {
        title: "SMS Conversations",
        href: "/sms",
        icon: MessageSquare,
    },
    {
        title: "Orders",
        href: "/orders",
        icon: ShoppingCart,
    },
    {
        title: "Bulk SMS",
        href: "/bulk-sms",
        icon: Send,
    },
    {
        title: "Analytics",
        href: "/analytics",
        icon: BarChart3,
    },
]

interface SidebarProps {
    className?: string
}

export function Sidebar({ className }: SidebarProps) {
    const pathname = usePathname()

    return (
        <div className={cn("pb-12 min-h-screen", className)}>
            <div className="space-y-4 py-4">
                <div className="px-3 py-2">
                    <div className="flex items-center gap-2 px-4 mb-6">
                        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary text-primary-foreground font-bold">
                            SR
                        </div>
                        <div>
                            <h2 className="text-lg font-semibold tracking-tight">
                                Serengeti Roots
                            </h2>
                            <p className="text-xs text-muted-foreground">
                                Tanzania Commerce
                            </p>
                        </div>
                    </div>
                    <Separator className="mb-4" />
                    <div className="space-y-1">
                        {sidebarNavItems.map((item) => (
                            <Button
                                key={item.href}
                                variant={pathname === item.href ? "secondary" : "ghost"}
                                className={cn(
                                    "w-full justify-start",
                                    pathname === item.href && "bg-muted font-medium"
                                )}
                                asChild
                            >
                                <Link href={item.href}>
                                    <item.icon className="mr-2 h-4 w-4" />
                                    {item.title}
                                </Link>
                            </Button>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    )
}

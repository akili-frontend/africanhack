"use client"

import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Input } from "@/components/ui/input"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Textarea } from "@/components/ui/textarea"
import { mockConversations, SMSConversation } from "@/lib/mock-data"
import { cn, formatPhoneNumber } from "@/lib/utils"
import { MoreVertical, Phone, Search, Send } from "lucide-react"
import { useState } from "react"

export default function SMSPage() {
    const [selectedConversation, setSelectedConversation] = useState<SMSConversation | null>(
        mockConversations[0]
    )
    const [searchQuery, setSearchQuery] = useState("")
    const [newMessage, setNewMessage] = useState("")

    const filteredConversations = mockConversations.filter(
        (conv) =>
            conv.customerName.toLowerCase().includes(searchQuery.toLowerCase()) ||
            conv.customerPhone.includes(searchQuery)
    )

    const handleSendMessage = () => {
        if (!newMessage.trim()) return
        // In real app, this would call the API
        console.log("Sending message:", newMessage)
        setNewMessage("")
    }

    return (
        <div className="space-y-6">
            <div>
                <h1 className="text-3xl font-bold tracking-tight">SMS Conversations</h1>
                <p className="text-muted-foreground">
                    View and respond to customer SMS messages
                </p>
            </div>

            <div className="grid gap-6 lg:grid-cols-3 h-[calc(100vh-220px)]">
                {/* Conversations List */}
                <Card className="lg:col-span-1">
                    <CardHeader className="pb-3">
                        <CardTitle className="text-lg">Conversations</CardTitle>
                        <div className="relative mt-2">
                            <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
                            <Input
                                placeholder="Search by name or phone..."
                                className="pl-8"
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                            />
                        </div>
                    </CardHeader>
                    <CardContent className="p-0">
                        <ScrollArea className="h-[calc(100vh-380px)]">
                            {filteredConversations.map((conv) => (
                                <div
                                    key={conv.id}
                                    className={cn(
                                        "flex items-center gap-3 p-4 cursor-pointer hover:bg-muted/50 transition-colors",
                                        selectedConversation?.id === conv.id && "bg-muted"
                                    )}
                                    onClick={() => setSelectedConversation(conv)}
                                >
                                    <Avatar>
                                        <AvatarFallback>
                                            {conv.customerName.split(" ").map((n) => n[0]).join("")}
                                        </AvatarFallback>
                                    </Avatar>
                                    <div className="flex-1 min-w-0">
                                        <div className="flex items-center justify-between">
                                            <p className="text-sm font-medium truncate">
                                                {conv.customerName}
                                            </p>
                                            <span className="text-xs text-muted-foreground">
                                                {new Date(conv.lastMessageTime).toLocaleTimeString("en-TZ", {
                                                    hour: "2-digit",
                                                    minute: "2-digit",
                                                })}
                                            </span>
                                        </div>
                                        <p className="text-xs text-muted-foreground truncate">
                                            {conv.lastMessage}
                                        </p>
                                    </div>
                                    {conv.unreadCount > 0 && (
                                        <Badge className="shrink-0">{conv.unreadCount}</Badge>
                                    )}
                                </div>
                            ))}
                        </ScrollArea>
                    </CardContent>
                </Card>

                {/* Chat View */}
                <Card className="lg:col-span-2 flex flex-col">
                    {selectedConversation ? (
                        <>
                            {/* Chat Header */}
                            <CardHeader className="pb-3 border-b">
                                <div className="flex items-center justify-between">
                                    <div className="flex items-center gap-3">
                                        <Avatar>
                                            <AvatarFallback>
                                                {selectedConversation.customerName
                                                    .split(" ")
                                                    .map((n) => n[0])
                                                    .join("")}
                                            </AvatarFallback>
                                        </Avatar>
                                        <div>
                                            <CardTitle className="text-lg">
                                                {selectedConversation.customerName}
                                            </CardTitle>
                                            <p className="text-sm text-muted-foreground">
                                                {formatPhoneNumber(selectedConversation.customerPhone)}
                                            </p>
                                        </div>
                                    </div>
                                    <div className="flex items-center gap-2">
                                        <Button variant="outline" size="icon">
                                            <Phone className="h-4 w-4" />
                                        </Button>
                                        <DropdownMenu>
                                            <DropdownMenuTrigger asChild>
                                                <Button variant="outline" size="icon">
                                                    <MoreVertical className="h-4 w-4" />
                                                </Button>
                                            </DropdownMenuTrigger>
                                            <DropdownMenuContent align="end">
                                                <DropdownMenuItem>View Customer</DropdownMenuItem>
                                                <DropdownMenuItem>View Orders</DropdownMenuItem>
                                                <DropdownMenuItem>Mark as Spam</DropdownMenuItem>
                                                <DropdownMenuItem className="text-destructive">
                                                    Block Number
                                                </DropdownMenuItem>
                                            </DropdownMenuContent>
                                        </DropdownMenu>
                                    </div>
                                </div>
                            </CardHeader>

                            {/* Messages */}
                            <CardContent className="flex-1 p-4 overflow-hidden">
                                <ScrollArea className="h-[calc(100vh-480px)]">
                                    <div className="space-y-4">
                                        {selectedConversation.messages.map((msg) => (
                                            <div
                                                key={msg.id}
                                                className={cn(
                                                    "flex",
                                                    msg.direction === "outbound" ? "justify-end" : "justify-start"
                                                )}
                                            >
                                                <div
                                                    className={cn(
                                                        "max-w-[70%] rounded-lg px-4 py-2",
                                                        msg.direction === "outbound"
                                                            ? "bg-primary text-primary-foreground"
                                                            : "bg-muted"
                                                    )}
                                                >
                                                    <p className="text-sm">{msg.message}</p>
                                                    <div
                                                        className={cn(
                                                            "flex items-center gap-2 mt-1",
                                                            msg.direction === "outbound"
                                                                ? "justify-end"
                                                                : "justify-start"
                                                        )}
                                                    >
                                                        <span
                                                            className={cn(
                                                                "text-xs",
                                                                msg.direction === "outbound"
                                                                    ? "text-primary-foreground/70"
                                                                    : "text-muted-foreground"
                                                            )}
                                                        >
                                                            {new Date(msg.timestamp).toLocaleTimeString("en-TZ", {
                                                                hour: "2-digit",
                                                                minute: "2-digit",
                                                            })}
                                                        </span>
                                                        {msg.direction === "outbound" && (
                                                            <Badge
                                                                variant={
                                                                    msg.status === "delivered"
                                                                        ? "success"
                                                                        : msg.status === "failed"
                                                                            ? "destructive"
                                                                            : "secondary"
                                                                }
                                                                className="text-xs h-4"
                                                            >
                                                                {msg.status}
                                                            </Badge>
                                                        )}
                                                    </div>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </ScrollArea>
                            </CardContent>

                            {/* Message Input */}
                            <div className="p-4 border-t">
                                <div className="flex gap-2">
                                    <Textarea
                                        placeholder="Type your message..."
                                        className="min-h-[60px] resize-none"
                                        value={newMessage}
                                        onChange={(e) => setNewMessage(e.target.value)}
                                        onKeyDown={(e) => {
                                            if (e.key === "Enter" && !e.shiftKey) {
                                                e.preventDefault()
                                                handleSendMessage()
                                            }
                                        }}
                                    />
                                    <Button
                                        size="icon"
                                        className="h-[60px] w-[60px]"
                                        onClick={handleSendMessage}
                                    >
                                        <Send className="h-5 w-5" />
                                    </Button>
                                </div>
                                <p className="text-xs text-muted-foreground mt-2">
                                    Press Enter to send, Shift+Enter for new line
                                </p>
                            </div>
                        </>
                    ) : (
                        <div className="flex-1 flex items-center justify-center text-muted-foreground">
                            Select a conversation to view messages
                        </div>
                    )}
                </Card>
            </div>
        </div>
    )
}

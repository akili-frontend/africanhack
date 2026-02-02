"use client"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogFooter,
    DialogHeader,
    DialogTitle,
    DialogTrigger,
} from "@/components/ui/dialog"
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuLabel,
    DropdownMenuSeparator,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from "@/components/ui/select"
import {
    Table,
    TableBody,
    TableCell,
    TableHead,
    TableHeader,
    TableRow,
} from "@/components/ui/table"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Textarea } from "@/components/ui/textarea"
import { useToast } from "@/components/ui/use-toast"
import { BulkSMSCampaign, customerGroups, mockCampaigns } from "@/lib/mock-data"
import { formatDate } from "@/lib/utils"
import {
    Calendar,
    CheckCircle,
    Clock,
    Copy,
    Eye,
    Loader2,
    MoreHorizontal,
    Plus,
    Send,
    Trash,
    Users,
    XCircle
} from "lucide-react"
import { useState } from "react"

const statusIcons = {
    draft: Clock,
    scheduled: Calendar,
    sending: Loader2,
    completed: CheckCircle,
    failed: XCircle,
}

const statusColors = {
    draft: "secondary",
    scheduled: "default",
    sending: "warning",
    completed: "success",
    failed: "destructive",
} as const

export default function BulkSMSPage() {
    const { toast } = useToast()
    const [campaigns, setCampaigns] = useState<BulkSMSCampaign[]>(mockCampaigns)
    const [isCreateOpen, setIsCreateOpen] = useState(false)
    const [newCampaign, setNewCampaign] = useState({
        name: "",
        message: "",
        recipientGroup: "",
        scheduleType: "now",
        scheduledDate: "",
        scheduledTime: "",
    })

    const messageCharCount = newCampaign.message.length
    const smsCount = Math.ceil(messageCharCount / 160) || 1
    const selectedGroup = customerGroups.find((g) => g.id === newCampaign.recipientGroup)

    const handleCreateCampaign = () => {
        if (!newCampaign.name || !newCampaign.message || !newCampaign.recipientGroup) {
            toast({
                title: "Error",
                description: "Please fill in all required fields",
                variant: "destructive",
            })
            return
        }

        const campaign: BulkSMSCampaign = {
            id: `camp-${Date.now()}`,
            name: newCampaign.name,
            message: newCampaign.message,
            recipients: selectedGroup?.count || 0,
            sent: 0,
            delivered: 0,
            failed: 0,
            status: newCampaign.scheduleType === "now" ? "sending" : "scheduled",
            scheduledAt:
                newCampaign.scheduleType === "schedule"
                    ? `${newCampaign.scheduledDate}T${newCampaign.scheduledTime}:00Z`
                    : undefined,
            createdAt: new Date().toISOString(),
        }

        setCampaigns([campaign, ...campaigns])
        setIsCreateOpen(false)
        setNewCampaign({
            name: "",
            message: "",
            recipientGroup: "",
            scheduleType: "now",
            scheduledDate: "",
            scheduledTime: "",
        })

        toast({
            title: "Campaign Created",
            description:
                newCampaign.scheduleType === "now"
                    ? "Your campaign is now being sent"
                    : "Your campaign has been scheduled",
        })
    }

    const campaignStats = {
        total: campaigns.length,
        active: campaigns.filter((c) => c.status === "sending").length,
        scheduled: campaigns.filter((c) => c.status === "scheduled").length,
        completed: campaigns.filter((c) => c.status === "completed").length,
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">Bulk SMS</h1>
                    <p className="text-muted-foreground">
                        Create and manage SMS marketing campaigns
                    </p>
                </div>
                <Dialog open={isCreateOpen} onOpenChange={setIsCreateOpen}>
                    <DialogTrigger asChild>
                        <Button>
                            <Plus className="mr-2 h-4 w-4" />
                            New Campaign
                        </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-2xl">
                        <DialogHeader>
                            <DialogTitle>Create New Campaign</DialogTitle>
                            <DialogDescription>
                                Send bulk SMS messages to your customers
                            </DialogDescription>
                        </DialogHeader>
                        <div className="space-y-4 py-4">
                            <div className="space-y-2">
                                <Label htmlFor="name">Campaign Name</Label>
                                <Input
                                    id="name"
                                    placeholder="e.g., January Sale Promo"
                                    value={newCampaign.name}
                                    onChange={(e) =>
                                        setNewCampaign({ ...newCampaign, name: e.target.value })
                                    }
                                />
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="recipients">Recipients</Label>
                                <Select
                                    value={newCampaign.recipientGroup}
                                    onValueChange={(value) =>
                                        setNewCampaign({ ...newCampaign, recipientGroup: value })
                                    }
                                >
                                    <SelectTrigger>
                                        <SelectValue placeholder="Select customer group" />
                                    </SelectTrigger>
                                    <SelectContent>
                                        {customerGroups.map((group) => (
                                            <SelectItem key={group.id} value={group.id}>
                                                <div className="flex items-center justify-between w-full">
                                                    <span>{group.name}</span>
                                                    <Badge variant="secondary" className="ml-2">
                                                        {group.count.toLocaleString()}
                                                    </Badge>
                                                </div>
                                            </SelectItem>
                                        ))}
                                    </SelectContent>
                                </Select>
                                {selectedGroup && (
                                    <p className="text-sm text-muted-foreground">
                                        This will send to {selectedGroup.count.toLocaleString()} customers
                                    </p>
                                )}
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="message">Message</Label>
                                <Textarea
                                    id="message"
                                    placeholder="Type your SMS message here..."
                                    className="min-h-[120px]"
                                    value={newCampaign.message}
                                    onChange={(e) =>
                                        setNewCampaign({ ...newCampaign, message: e.target.value })
                                    }
                                />
                                <div className="flex items-center justify-between text-sm text-muted-foreground">
                                    <span>
                                        {messageCharCount} characters ({smsCount} SMS
                                        {smsCount > 1 ? "s" : ""} per recipient)
                                    </span>
                                    <span>Max 480 characters (3 SMS)</span>
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label>Send Time</Label>
                                <Tabs
                                    value={newCampaign.scheduleType}
                                    onValueChange={(value) =>
                                        setNewCampaign({ ...newCampaign, scheduleType: value })
                                    }
                                >
                                    <TabsList className="grid w-full grid-cols-2">
                                        <TabsTrigger value="now">Send Now</TabsTrigger>
                                        <TabsTrigger value="schedule">Schedule</TabsTrigger>
                                    </TabsList>
                                    <TabsContent value="schedule" className="mt-4">
                                        <div className="grid grid-cols-2 gap-4">
                                            <div className="space-y-2">
                                                <Label htmlFor="date">Date</Label>
                                                <Input
                                                    id="date"
                                                    type="date"
                                                    value={newCampaign.scheduledDate}
                                                    onChange={(e) =>
                                                        setNewCampaign({
                                                            ...newCampaign,
                                                            scheduledDate: e.target.value,
                                                        })
                                                    }
                                                />
                                            </div>
                                            <div className="space-y-2">
                                                <Label htmlFor="time">Time</Label>
                                                <Input
                                                    id="time"
                                                    type="time"
                                                    value={newCampaign.scheduledTime}
                                                    onChange={(e) =>
                                                        setNewCampaign({
                                                            ...newCampaign,
                                                            scheduledTime: e.target.value,
                                                        })
                                                    }
                                                />
                                            </div>
                                        </div>
                                    </TabsContent>
                                </Tabs>
                            </div>

                            {selectedGroup && (
                                <Card className="bg-muted/50">
                                    <CardContent className="pt-4">
                                        <div className="grid grid-cols-3 gap-4 text-center">
                                            <div>
                                                <p className="text-2xl font-bold">
                                                    {selectedGroup.count.toLocaleString()}
                                                </p>
                                                <p className="text-xs text-muted-foreground">Recipients</p>
                                            </div>
                                            <div>
                                                <p className="text-2xl font-bold">{smsCount}</p>
                                                <p className="text-xs text-muted-foreground">SMS per person</p>
                                            </div>
                                            <div>
                                                <p className="text-2xl font-bold">
                                                    {(selectedGroup.count * smsCount).toLocaleString()}
                                                </p>
                                                <p className="text-xs text-muted-foreground">Total SMS</p>
                                            </div>
                                        </div>
                                    </CardContent>
                                </Card>
                            )}
                        </div>
                        <DialogFooter>
                            <Button variant="outline" onClick={() => setIsCreateOpen(false)}>
                                Cancel
                            </Button>
                            <Button onClick={handleCreateCampaign}>
                                <Send className="mr-2 h-4 w-4" />
                                {newCampaign.scheduleType === "now" ? "Send Now" : "Schedule Campaign"}
                            </Button>
                        </DialogFooter>
                    </DialogContent>
                </Dialog>
            </div>

            {/* Stats Cards */}
            <div className="grid gap-4 md:grid-cols-4">
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-muted-foreground">
                            Total Campaigns
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{campaignStats.total}</div>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-muted-foreground">
                            Active
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold text-yellow-600">
                            {campaignStats.active}
                        </div>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-muted-foreground">
                            Scheduled
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold text-blue-600">
                            {campaignStats.scheduled}
                        </div>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-muted-foreground">
                            Completed
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold text-green-600">
                            {campaignStats.completed}
                        </div>
                    </CardContent>
                </Card>
            </div>

            {/* Campaigns Table */}
            <Card>
                <CardHeader>
                    <CardTitle>All Campaigns</CardTitle>
                    <CardDescription>View and manage your SMS campaigns</CardDescription>
                </CardHeader>
                <CardContent>
                    <Table>
                        <TableHeader>
                            <TableRow>
                                <TableHead>Campaign</TableHead>
                                <TableHead>Recipients</TableHead>
                                <TableHead>Progress</TableHead>
                                <TableHead>Delivery Rate</TableHead>
                                <TableHead>Status</TableHead>
                                <TableHead>Created</TableHead>
                                <TableHead className="text-right">Actions</TableHead>
                            </TableRow>
                        </TableHeader>
                        <TableBody>
                            {campaigns.map((campaign) => {
                                const StatusIcon = statusIcons[campaign.status]
                                const deliveryRate =
                                    campaign.sent > 0
                                        ? ((campaign.delivered / campaign.sent) * 100).toFixed(1)
                                        : 0
                                const progress =
                                    campaign.recipients > 0
                                        ? ((campaign.sent / campaign.recipients) * 100).toFixed(0)
                                        : 0

                                return (
                                    <TableRow key={campaign.id}>
                                        <TableCell>
                                            <div>
                                                <p className="font-medium">{campaign.name}</p>
                                                <p className="text-xs text-muted-foreground truncate max-w-[250px]">
                                                    {campaign.message}
                                                </p>
                                            </div>
                                        </TableCell>
                                        <TableCell>
                                            <div className="flex items-center gap-1">
                                                <Users className="h-4 w-4 text-muted-foreground" />
                                                {campaign.recipients.toLocaleString()}
                                            </div>
                                        </TableCell>
                                        <TableCell>
                                            <div className="space-y-1">
                                                <div className="flex items-center gap-2">
                                                    <div className="w-24 h-2 bg-muted rounded-full overflow-hidden">
                                                        <div
                                                            className="h-full bg-primary rounded-full"
                                                            style={{ width: `${progress}%` }}
                                                        />
                                                    </div>
                                                    <span className="text-xs text-muted-foreground">
                                                        {progress}%
                                                    </span>
                                                </div>
                                                <p className="text-xs text-muted-foreground">
                                                    {campaign.sent.toLocaleString()} / {campaign.recipients.toLocaleString()}
                                                </p>
                                            </div>
                                        </TableCell>
                                        <TableCell>
                                            {campaign.sent > 0 ? (
                                                <div className="space-y-1">
                                                    <p className="font-medium">{deliveryRate}%</p>
                                                    <p className="text-xs text-muted-foreground">
                                                        {campaign.delivered.toLocaleString()} delivered
                                                    </p>
                                                </div>
                                            ) : (
                                                <span className="text-muted-foreground">-</span>
                                            )}
                                        </TableCell>
                                        <TableCell>
                                            <Badge
                                                variant={statusColors[campaign.status]}
                                                className="gap-1"
                                            >
                                                <StatusIcon
                                                    className={`h-3 w-3 ${campaign.status === "sending" ? "animate-spin" : ""
                                                        }`}
                                                />
                                                {campaign.status}
                                            </Badge>
                                            {campaign.scheduledAt && campaign.status === "scheduled" && (
                                                <p className="text-xs text-muted-foreground mt-1">
                                                    {formatDate(campaign.scheduledAt)}
                                                </p>
                                            )}
                                        </TableCell>
                                        <TableCell className="text-sm text-muted-foreground">
                                            {formatDate(campaign.createdAt)}
                                        </TableCell>
                                        <TableCell className="text-right">
                                            <DropdownMenu>
                                                <DropdownMenuTrigger asChild>
                                                    <Button variant="ghost" size="icon">
                                                        <MoreHorizontal className="h-4 w-4" />
                                                    </Button>
                                                </DropdownMenuTrigger>
                                                <DropdownMenuContent align="end">
                                                    <DropdownMenuLabel>Actions</DropdownMenuLabel>
                                                    <DropdownMenuItem>
                                                        <Eye className="mr-2 h-4 w-4" />
                                                        View Details
                                                    </DropdownMenuItem>
                                                    <DropdownMenuItem>
                                                        <Copy className="mr-2 h-4 w-4" />
                                                        Duplicate
                                                    </DropdownMenuItem>
                                                    <DropdownMenuSeparator />
                                                    <DropdownMenuItem className="text-destructive">
                                                        <Trash className="mr-2 h-4 w-4" />
                                                        Delete
                                                    </DropdownMenuItem>
                                                </DropdownMenuContent>
                                            </DropdownMenu>
                                        </TableCell>
                                    </TableRow>
                                )
                            })}
                        </TableBody>
                    </Table>
                </CardContent>
            </Card>
        </div>
    )
}

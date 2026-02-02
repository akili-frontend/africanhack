"use client"

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
    Card,
    CardContent,
    CardDescription,
    CardHeader,
    CardTitle,
} from "@/components/ui/card"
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
import { Textarea } from "@/components/ui/textarea"
import { useToast } from "@/components/ui/use-toast"
import { formatCurrency } from "@/lib/utils"
import {
    Eye,
    ImageIcon,
    MoreHorizontal,
    Package,
    Pencil,
    Plus,
    Search,
    Trash,
} from "lucide-react"
import { useState } from "react"

interface Product {
    id: string
    shortCode: string
    name: string
    description: string
    price: number
    category: string
    stock: number
    status: "active" | "inactive" | "out_of_stock"
    createdAt: string
}

const categories = [
    { id: "food", name: "Vyakula (Food)" },
    { id: "electronics", name: "Electronics" },
    { id: "fashion", name: "Nguo (Fashion)" },
    { id: "home", name: "Nyumba (Home)" },
]

const initialProducts: Product[] = [
    {
        id: "PROD-001",
        shortCode: "101",
        name: "Maharage Safi (1kg)",
        description: "High quality beans from Arusha region",
        price: 3500,
        category: "food",
        stock: 150,
        status: "active",
        createdAt: "2026-01-15T10:00:00Z",
    },
    {
        id: "PROD-002",
        shortCode: "102",
        name: "Mchele wa Mbeya (5kg)",
        description: "Premium rice from Mbeya highlands",
        price: 18000,
        category: "food",
        stock: 80,
        status: "active",
        createdAt: "2026-01-15T10:00:00Z",
    },
    {
        id: "PROD-003",
        shortCode: "201",
        name: "Samsung Galaxy A14",
        description: "Latest Samsung smartphone with 4GB RAM",
        price: 450000,
        category: "electronics",
        stock: 25,
        status: "active",
        createdAt: "2026-01-20T14:00:00Z",
    },
    {
        id: "PROD-004",
        shortCode: "301",
        name: "Vitenge Set",
        description: "Beautiful African print fabric set",
        price: 25000,
        category: "fashion",
        stock: 0,
        status: "out_of_stock",
        createdAt: "2026-01-22T09:00:00Z",
    },
    {
        id: "PROD-005",
        shortCode: "401",
        name: "Blender",
        description: "Heavy duty kitchen blender 1500W",
        price: 85000,
        category: "home",
        stock: 12,
        status: "active",
        createdAt: "2026-01-25T11:00:00Z",
    },
]

export default function ProductsPage() {
    const { toast } = useToast()
    const [products, setProducts] = useState<Product[]>(initialProducts)
    const [searchQuery, setSearchQuery] = useState("")
    const [categoryFilter, setCategoryFilter] = useState<string>("all")
    const [isAddOpen, setIsAddOpen] = useState(false)
    const [editingProduct, setEditingProduct] = useState<Product | null>(null)
    const [newProduct, setNewProduct] = useState({
        name: "",
        description: "",
        price: "",
        category: "",
        stock: "",
        shortCode: "",
    })

    const filteredProducts = products.filter((product) => {
        const matchesSearch =
            product.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
            product.shortCode.includes(searchQuery)
        const matchesCategory =
            categoryFilter === "all" || product.category === categoryFilter
        return matchesSearch && matchesCategory
    })

    const productStats = {
        total: products.length,
        active: products.filter((p) => p.status === "active").length,
        outOfStock: products.filter((p) => p.status === "out_of_stock").length,
        totalValue: products.reduce((sum, p) => sum + p.price * p.stock, 0),
    }

    const handleAddProduct = () => {
        if (
            !newProduct.name ||
            !newProduct.price ||
            !newProduct.category ||
            !newProduct.shortCode
        ) {
            toast({
                title: "Error",
                description: "Please fill in all required fields",
                variant: "destructive",
            })
            return
        }

        const product: Product = {
            id: `PROD-${Date.now()}`,
            shortCode: newProduct.shortCode,
            name: newProduct.name,
            description: newProduct.description,
            price: parseInt(newProduct.price),
            category: newProduct.category,
            stock: parseInt(newProduct.stock) || 0,
            status: parseInt(newProduct.stock) > 0 ? "active" : "out_of_stock",
            createdAt: new Date().toISOString(),
        }

        setProducts([product, ...products])
        setIsAddOpen(false)
        setNewProduct({
            name: "",
            description: "",
            price: "",
            category: "",
            stock: "",
            shortCode: "",
        })

        toast({
            title: "Product Added",
            description: `${product.name} has been added to your catalog`,
        })
    }

    const handleDeleteProduct = (productId: string) => {
        setProducts(products.filter((p) => p.id !== productId))
        toast({
            title: "Product Deleted",
            description: "The product has been removed from your catalog",
        })
    }

    const getNextShortCode = (categoryId: string) => {
        const categoryPrefix: Record<string, number> = {
            food: 100,
            electronics: 200,
            fashion: 300,
            home: 400,
        }
        const prefix = categoryPrefix[categoryId] || 500
        const categoryProducts = products.filter((p) => p.category === categoryId)
        const maxCode = categoryProducts.reduce((max, p) => {
            const code = parseInt(p.shortCode)
            return code > max ? code : max
        }, prefix)
        return (maxCode + 1).toString()
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight">Products</h1>
                    <p className="text-muted-foreground">
                        Add and manage your product catalog
                    </p>
                </div>
                <Dialog open={isAddOpen} onOpenChange={setIsAddOpen}>
                    <DialogTrigger asChild>
                        <Button>
                            <Plus className="mr-2 h-4 w-4" />
                            Add Product
                        </Button>
                    </DialogTrigger>
                    <DialogContent className="max-w-2xl">
                        <DialogHeader>
                            <DialogTitle>Add New Product</DialogTitle>
                            <DialogDescription>
                                Add a new product to your catalog. Customers can order via SMS
                                using the short code.
                            </DialogDescription>
                        </DialogHeader>
                        <div className="grid gap-4 py-4">
                            <div className="grid grid-cols-2 gap-4">
                                <div className="space-y-2">
                                    <Label htmlFor="name">Product Name *</Label>
                                    <Input
                                        id="name"
                                        placeholder="e.g., Mchele wa Mbeya (5kg)"
                                        value={newProduct.name}
                                        onChange={(e) =>
                                            setNewProduct({ ...newProduct, name: e.target.value })
                                        }
                                    />
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="category">Category *</Label>
                                    <Select
                                        value={newProduct.category}
                                        onValueChange={(value) => {
                                            setNewProduct({
                                                ...newProduct,
                                                category: value,
                                                shortCode: getNextShortCode(value),
                                            })
                                        }}
                                    >
                                        <SelectTrigger>
                                            <SelectValue placeholder="Select category" />
                                        </SelectTrigger>
                                        <SelectContent>
                                            {categories.map((cat) => (
                                                <SelectItem key={cat.id} value={cat.id}>
                                                    {cat.name}
                                                </SelectItem>
                                            ))}
                                        </SelectContent>
                                    </Select>
                                </div>
                            </div>

                            <div className="space-y-2">
                                <Label htmlFor="description">Description</Label>
                                <Textarea
                                    id="description"
                                    placeholder="Describe your product..."
                                    value={newProduct.description}
                                    onChange={(e) =>
                                        setNewProduct({
                                            ...newProduct,
                                            description: e.target.value,
                                        })
                                    }
                                />
                            </div>

                            <div className="grid grid-cols-3 gap-4">
                                <div className="space-y-2">
                                    <Label htmlFor="price">Price (TZS) *</Label>
                                    <Input
                                        id="price"
                                        type="number"
                                        placeholder="e.g., 15000"
                                        value={newProduct.price}
                                        onChange={(e) =>
                                            setNewProduct({ ...newProduct, price: e.target.value })
                                        }
                                    />
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="stock">Stock Quantity</Label>
                                    <Input
                                        id="stock"
                                        type="number"
                                        placeholder="e.g., 50"
                                        value={newProduct.stock}
                                        onChange={(e) =>
                                            setNewProduct({ ...newProduct, stock: e.target.value })
                                        }
                                    />
                                </div>
                                <div className="space-y-2">
                                    <Label htmlFor="shortCode">SMS Short Code *</Label>
                                    <Input
                                        id="shortCode"
                                        placeholder="e.g., 103"
                                        value={newProduct.shortCode}
                                        onChange={(e) =>
                                            setNewProduct({
                                                ...newProduct,
                                                shortCode: e.target.value,
                                            })
                                        }
                                    />
                                    <p className="text-xs text-muted-foreground">
                                        Customers text &quot;BUY {newProduct.shortCode || "XXX"}&quot; to order
                                    </p>
                                </div>
                            </div>

                            <Card className="bg-muted/50">
                                <CardContent className="pt-4">
                                    <div className="flex items-center gap-4">
                                        <div className="flex h-16 w-16 items-center justify-center rounded-lg border-2 border-dashed border-muted-foreground/25">
                                            <ImageIcon className="h-8 w-8 text-muted-foreground/50" />
                                        </div>
                                        <div>
                                            <p className="text-sm font-medium">Product Image</p>
                                            <p className="text-xs text-muted-foreground">
                                                Image upload coming soon. Products work via SMS without
                                                images.
                                            </p>
                                        </div>
                                    </div>
                                </CardContent>
                            </Card>
                        </div>
                        <DialogFooter>
                            <Button variant="outline" onClick={() => setIsAddOpen(false)}>
                                Cancel
                            </Button>
                            <Button onClick={handleAddProduct}>
                                <Package className="mr-2 h-4 w-4" />
                                Add Product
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
                            Total Products
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{productStats.total}</div>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-muted-foreground">
                            Active
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold text-green-600">
                            {productStats.active}
                        </div>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-muted-foreground">
                            Out of Stock
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold text-red-600">
                            {productStats.outOfStock}
                        </div>
                    </CardContent>
                </Card>
                <Card>
                    <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium text-muted-foreground">
                            Inventory Value
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">
                            {formatCurrency(productStats.totalValue)}
                        </div>
                    </CardContent>
                </Card>
            </div>

            {/* Products Table */}
            <Card>
                <CardHeader>
                    <div className="flex items-center justify-between">
                        <div>
                            <CardTitle>All Products</CardTitle>
                            <CardDescription>
                                Manage your product catalog for SMS commerce
                            </CardDescription>
                        </div>
                        <div className="flex items-center gap-2">
                            <div className="relative">
                                <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
                                <Input
                                    placeholder="Search products..."
                                    className="pl-8 w-[250px]"
                                    value={searchQuery}
                                    onChange={(e) => setSearchQuery(e.target.value)}
                                />
                            </div>
                            <Select value={categoryFilter} onValueChange={setCategoryFilter}>
                                <SelectTrigger className="w-[180px]">
                                    <SelectValue placeholder="Filter category" />
                                </SelectTrigger>
                                <SelectContent>
                                    <SelectItem value="all">All Categories</SelectItem>
                                    {categories.map((cat) => (
                                        <SelectItem key={cat.id} value={cat.id}>
                                            {cat.name}
                                        </SelectItem>
                                    ))}
                                </SelectContent>
                            </Select>
                        </div>
                    </div>
                </CardHeader>
                <CardContent>
                    <Table>
                        <TableHeader>
                            <TableRow>
                                <TableHead>Short Code</TableHead>
                                <TableHead>Product</TableHead>
                                <TableHead>Category</TableHead>
                                <TableHead>Price</TableHead>
                                <TableHead>Stock</TableHead>
                                <TableHead>Status</TableHead>
                                <TableHead className="text-right">Actions</TableHead>
                            </TableRow>
                        </TableHeader>
                        <TableBody>
                            {filteredProducts.map((product) => (
                                <TableRow key={product.id}>
                                    <TableCell>
                                        <Badge variant="outline" className="font-mono">
                                            {product.shortCode}
                                        </Badge>
                                    </TableCell>
                                    <TableCell>
                                        <div>
                                            <p className="font-medium">{product.name}</p>
                                            <p className="text-xs text-muted-foreground truncate max-w-[200px]">
                                                {product.description}
                                            </p>
                                        </div>
                                    </TableCell>
                                    <TableCell>
                                        <Badge variant="secondary">
                                            {categories.find((c) => c.id === product.category)?.name ||
                                                product.category}
                                        </Badge>
                                    </TableCell>
                                    <TableCell className="font-medium">
                                        {formatCurrency(product.price)}
                                    </TableCell>
                                    <TableCell>{product.stock}</TableCell>
                                    <TableCell>
                                        <Badge
                                            variant={
                                                product.status === "active"
                                                    ? "success"
                                                    : product.status === "out_of_stock"
                                                        ? "destructive"
                                                        : "secondary"
                                            }
                                        >
                                            {product.status === "out_of_stock"
                                                ? "Out of Stock"
                                                : product.status}
                                        </Badge>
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
                                                    <Pencil className="mr-2 h-4 w-4" />
                                                    Edit Product
                                                </DropdownMenuItem>
                                                <DropdownMenuSeparator />
                                                <DropdownMenuItem
                                                    className="text-destructive"
                                                    onClick={() => handleDeleteProduct(product.id)}
                                                >
                                                    <Trash className="mr-2 h-4 w-4" />
                                                    Delete Product
                                                </DropdownMenuItem>
                                            </DropdownMenuContent>
                                        </DropdownMenu>
                                    </TableCell>
                                </TableRow>
                            ))}
                        </TableBody>
                    </Table>
                </CardContent>
            </Card>

            {/* SMS Info Card */}
            <Card className="bg-primary/5 border-primary/20">
                <CardHeader>
                    <CardTitle className="text-lg">📱 How SMS Ordering Works</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="grid gap-4 md:grid-cols-3">
                        <div className="space-y-1">
                            <p className="font-medium">1. Customer texts</p>
                            <p className="text-sm text-muted-foreground">
                                Customer sends <code className="bg-muted px-1 rounded">BUY 101</code> to
                                your short code
                            </p>
                        </div>
                        <div className="space-y-1">
                            <p className="font-medium">2. System responds</p>
                            <p className="text-sm text-muted-foreground">
                                Auto-reply with product details and payment instructions
                            </p>
                        </div>
                        <div className="space-y-1">
                            <p className="font-medium">3. Order created</p>
                            <p className="text-sm text-muted-foreground">
                                Order appears in your dashboard for fulfillment
                            </p>
                        </div>
                    </div>
                </CardContent>
            </Card>
        </div>
    )
}

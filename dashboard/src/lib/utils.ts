import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs))
}

export function formatCurrency(amount: number): string {
    return new Intl.NumberFormat('sw-TZ', {
        style: 'currency',
        currency: 'TZS',
        minimumFractionDigits: 0,
    }).format(amount)
}

export function formatDate(date: string | Date): string {
    return new Intl.DateTimeFormat('en-TZ', {
        dateStyle: 'medium',
        timeStyle: 'short',
    }).format(new Date(date))
}

export function formatPhoneNumber(phone: string): string {
    // Format Tanzanian phone numbers
    if (phone.startsWith('+255')) {
        return phone.replace(/(\+255)(\d{3})(\d{3})(\d{3})/, '$1 $2 $3 $4')
    }
    return phone
}

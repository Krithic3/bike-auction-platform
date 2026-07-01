import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { AuctionCard, AuctionCardSkeleton } from '@/components/auction/AuctionCard'
import { Button } from '@/components/ui/button'
import api from '@/lib/api'

const tabs = [
  { key: 'live', label: 'Live' },
  { key: 'scheduled', label: 'Upcoming' },
  { key: 'completed', label: 'Completed' },
]

export default function AuctionsPage() {
  const [status, setStatus] = useState('live')
  const [search, setSearch] = useState('')

  const { data: auctions, isLoading } = useQuery({
    queryKey: ['auctions', status, search],
    queryFn: async () => {
      const params = new URLSearchParams({ status, page_size: '24' })
      if (search) params.set('search', search)
      const { data } = await api.get(`/auctions?${params}`)
      return data.data
    },
  })

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Motorcycle Auctions</h1>
        <p className="text-muted-foreground">Browse and bid on premium used motorcycles</p>
      </div>

      <div className="flex flex-col sm:flex-row gap-4 mb-8">
        <div className="flex gap-2">
          {tabs.map((tab) => (
            <Button
              key={tab.key}
              variant={status === tab.key ? 'default' : 'outline'}
              onClick={() => setStatus(tab.key)}
            >
              {tab.label}
            </Button>
          ))}
        </div>
        <input
          type="search"
          placeholder="Search auctions..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="flex h-10 w-full sm:max-w-xs rounded-md border border-input bg-background px-3 py-2 text-sm"
        />
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {isLoading
          ? Array.from({ length: 6 }).map((_, i) => <AuctionCardSkeleton key={i} />)
          : auctions?.length > 0
            ? auctions.map((auction) => <AuctionCard key={auction.id} auction={auction} />)
            : (
              <p className="col-span-full text-center text-muted-foreground py-16">
                No {status} auctions found.
              </p>
            )}
      </div>
    </div>
  )
}

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { Gavel, Heart, History, User } from 'lucide-react'
import { AuctionCard, AuctionCardSkeleton } from '@/components/auction/AuctionCard'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useAuth } from '@/context/AuthContext'
import api from '@/lib/api'
import { formatCurrency, formatDate } from '@/lib/utils'

const tabs = [
  { key: 'live', label: 'Live Auctions', icon: Gavel },
  { key: 'scheduled', label: 'Upcoming', icon: History },
  { key: 'completed', label: 'Completed', icon: History },
  { key: 'watchlist', label: 'Watchlist', icon: Heart },
  { key: 'bids', label: 'My Bids', icon: History },
  { key: 'profile', label: 'Profile', icon: User },
]

export default function DashboardPage() {
  const { user } = useAuth()
  const [tab, setTab] = useState('live')

  const { data: auctions, isLoading } = useQuery({
    queryKey: ['dashboard-auctions', tab],
    queryFn: async () => {
      if (tab === 'watchlist' || tab === 'bids' || tab === 'profile') return []
      const { data } = await api.get(`/auctions?status=${tab}&page_size=12`)
      return data.data
    },
    enabled: ['live', 'scheduled', 'completed'].includes(tab),
  })

  const { data: watchlist } = useQuery({
    queryKey: ['watchlist'],
    queryFn: async () => {
      const { data } = await api.get('/watchlist')
      return data.data
    },
    enabled: tab === 'watchlist',
  })

  const { data: myBids } = useQuery({
    queryKey: ['my-bids'],
    queryFn: async () => {
      const { data } = await api.get('/bids/my-bids')
      return data.data
    },
    enabled: tab === 'bids',
  })

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold">Welcome, {user?.full_name || user?.username}</h1>
        <p className="text-muted-foreground">Manage your auctions, bids, and watchlist</p>
      </div>

      <div className="flex flex-wrap gap-2 mb-8">
        {tabs.map((t) => (
          <Button
            key={t.key}
            variant={tab === t.key ? 'default' : 'outline'}
            onClick={() => setTab(t.key)}
            className="gap-2"
          >
            <t.icon className="h-4 w-4" />
            {t.label}
          </Button>
        ))}
      </div>

      {tab === 'profile' && (
        <Card>
          <CardHeader>
            <CardTitle>Your Profile</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div><span className="text-muted-foreground">Username</span><p className="font-medium">{user?.username}</p></div>
              <div><span className="text-muted-foreground">Email</span><p className="font-medium">{user?.email}</p></div>
              <div><span className="text-muted-foreground">Full Name</span><p className="font-medium">{user?.full_name || '—'}</p></div>
              <div><span className="text-muted-foreground">Role</span><Badge className="capitalize">{user?.role}</Badge></div>
              <div><span className="text-muted-foreground">Member Since</span><p className="font-medium">{user?.created_at ? formatDate(user.created_at) : '—'}</p></div>
            </div>
          </CardContent>
        </Card>
      )}

      {tab === 'watchlist' && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {watchlist?.length > 0
            ? watchlist.map((item) => item.auction && <AuctionCard key={item.id} auction={item.auction} />)
            : <p className="col-span-full text-center text-muted-foreground py-12">Your watchlist is empty.</p>}
        </div>
      )}

      {tab === 'bids' && (
        <Card>
          <CardContent className="p-0">
            <div className="divide-y">
              {myBids?.length > 0 ? myBids.map((bid) => (
                <div key={bid.id} className="flex items-center justify-between p-4">
                  <div>
                    <Link to={`/auctions/${bid.auction_id}`} className="font-medium hover:text-primary">
                      Auction #{bid.auction_id}
                    </Link>
                    <p className="text-sm text-muted-foreground">{formatDate(bid.created_at)}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-bold text-primary">{formatCurrency(bid.amount)}</p>
                    {bid.is_winning && <Badge variant="success">Winning</Badge>}
                  </div>
                </div>
              )) : (
                <p className="text-center text-muted-foreground py-12">No bids placed yet.</p>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {['live', 'scheduled', 'completed'].includes(tab) && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {isLoading
            ? Array.from({ length: 6 }).map((_, i) => <AuctionCardSkeleton key={i} />)
            : auctions?.length > 0
              ? auctions.map((auction) => <AuctionCard key={auction.id} auction={auction} />)
              : <p className="col-span-full text-center text-muted-foreground py-12">No auctions found.</p>}
        </div>
      )}
    </div>
  )
}

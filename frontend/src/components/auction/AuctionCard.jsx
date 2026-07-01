import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Clock, Gavel } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { formatCurrency } from '@/lib/utils'

const statusVariants = {
  live: 'success',
  scheduled: 'warning',
  completed: 'secondary',
  draft: 'outline',
  cancelled: 'destructive',
}

export function AuctionCard({ auction }) {
  const image = auction.bike?.images?.[0] || 'https://images.unsplash.com/photo-1558981403-c5f9899a28bc?w=400'
  const currentBid = auction.current_bid > 0 ? auction.current_bid : auction.starting_price

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -4 }}
      transition={{ duration: 0.2 }}
    >
      <Link to={`/auctions/${auction.id}`}>
        <Card className="overflow-hidden hover:shadow-lg transition-shadow group">
          <div className="relative aspect-[16/10] overflow-hidden">
            <img
              src={image}
              alt={auction.title}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            />
            <Badge
              variant={statusVariants[auction.status] || 'default'}
              className="absolute top-3 left-3 capitalize"
            >
              {auction.status}
            </Badge>
            {auction.status === 'live' && (
              <div className="absolute top-3 right-3 flex items-center gap-1 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded-full animate-pulse">
                <span className="h-2 w-2 rounded-full bg-white" />
                LIVE
              </div>
            )}
          </div>
          <CardContent className="p-4 space-y-3">
            <div>
              <h3 className="font-semibold text-lg line-clamp-1">{auction.title}</h3>
              {auction.bike && (
                <p className="text-sm text-muted-foreground">
                  {auction.bike.year} {auction.bike.make} {auction.bike.model}
                </p>
              )}
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">Current Bid</p>
                <p className="text-xl font-bold text-primary">{formatCurrency(currentBid)}</p>
              </div>
              <div className="text-right">
                <div className="flex items-center gap-1 text-sm text-muted-foreground">
                  <Gavel className="h-3.5 w-3.5" />
                  {auction.bid_count} bids
                </div>
              </div>
            </div>
            {auction.reserve_price && (
              <div className="flex items-center gap-2 text-xs">
                <span className={auction.reserve_met ? 'text-emerald-500' : 'text-amber-500'}>
                  {auction.reserve_met ? '✓ Reserve met' : 'Reserve not met'}
                </span>
              </div>
            )}
          </CardContent>
        </Card>
      </Link>
    </motion.div>
  )
}

export function AuctionCardSkeleton() {
  return (
    <Card className="overflow-hidden">
      <div className="aspect-[16/10] bg-muted animate-pulse" />
      <CardContent className="p-4 space-y-3">
        <div className="h-5 bg-muted rounded animate-pulse w-3/4" />
        <div className="h-4 bg-muted rounded animate-pulse w-1/2" />
        <div className="h-8 bg-muted rounded animate-pulse w-1/3" />
      </CardContent>
    </Card>
  )
}

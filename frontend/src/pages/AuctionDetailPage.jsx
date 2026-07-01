import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Gavel, Heart, MapPin, Clock, Shield, Wifi, WifiOff } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import { useAuth } from '@/context/AuthContext'
import { useToast } from '@/components/ui/toast'
import { useSocket } from '@/hooks/useSocket'
import { useCountdown } from '@/hooks/useCountdown'
import api, { getErrorMessage } from '@/lib/api'
import { formatCurrency, formatDate, getMinBid } from '@/lib/utils'

export default function AuctionDetailPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const { toast } = useToast()
  const queryClient = useQueryClient()
  const [bidAmount, setBidAmount] = useState('')
  const { connected, lastBid, auctionUpdate } = useSocket(Number(id))

  const { data: auction, isLoading } = useQuery({
    queryKey: ['auction', id],
    queryFn: async () => {
      const { data } = await api.get(`/auctions/${id}`)
      return data.data
    },
    refetchInterval: 30000,
  })

  const { data: bidHistory } = useQuery({
    queryKey: ['bid-history', id],
    queryFn: async () => {
      const { data } = await api.get(`/bids/auctions/${id}/history`)
      return data.data
    },
    refetchInterval: 10000,
  })

  const [liveBid, setLiveBid] = useState(null)
  const [liveAuction, setLiveAuction] = useState(null)

  useEffect(() => {
    if (lastBid?.auction) {
      setLiveAuction(lastBid.auction)
      setLiveBid(lastBid.bid)
    }
  }, [lastBid])

  useEffect(() => {
    if (auctionUpdate) {
      setLiveAuction((prev) => ({ ...prev, ...auctionUpdate }))
    }
  }, [auctionUpdate])

  const currentAuction = { ...auction, ...liveAuction }
  const currentBid = liveAuction?.current_bid ?? auction?.current_bid ?? 0
  const bidCount = liveAuction?.bid_count ?? auction?.bid_count ?? 0

  const countdown = useCountdown(auction?.end_time, auction?.status === 'live')

  const placeBid = useMutation({
    mutationFn: async (amount) => {
      const { data } = await api.post(`/bids/auctions/${id}`, { amount })
      return data.data
    },
    onSuccess: () => {
      toast({ title: 'Bid placed!', description: 'Your bid has been recorded.' })
      setBidAmount('')
      queryClient.invalidateQueries({ queryKey: ['auction', id] })
      queryClient.invalidateQueries({ queryKey: ['bid-history', id] })
    },
    onError: (error) => {
      toast({ title: 'Bid failed', description: getErrorMessage(error), variant: 'destructive' })
    },
  })

  const toggleWatchlist = useMutation({
    mutationFn: async () => {
      await api.post('/watchlist', { auction_id: Number(id) })
    },
    onSuccess: () => toast({ title: 'Added to watchlist' }),
    onError: (error) => toast({ title: 'Error', description: getErrorMessage(error), variant: 'destructive' }),
  })

  const handleBid = (e) => {
    e.preventDefault()
    if (!user) {
      toast({ title: 'Sign in required', description: 'Please sign in to place a bid.' })
      return
    }
    placeBid.mutate(Number(bidAmount))
  }

  if (isLoading) {
    return (
      <div className="container mx-auto px-4 py-8 space-y-6">
        <Skeleton className="h-96 w-full" />
        <Skeleton className="h-32 w-full" />
      </div>
    )
  }

  if (!auction) {
    return <div className="container mx-auto px-4 py-16 text-center">Auction not found</div>
  }

  const images = auction.bike?.images || []
  const minBid = getMinBid({ ...auction, current_bid: currentBid })
  const isLive = auction.status === 'live'

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="grid lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <div className="relative aspect-video rounded-xl overflow-hidden bg-muted">
            <img
              src={images[0] || 'https://images.unsplash.com/photo-1558981403-c5f9899a28bc?w=800'}
              alt={auction.title}
              className="w-full h-full object-cover"
            />
            {isLive && (
              <Badge variant="success" className="absolute top-4 left-4 animate-pulse">
                LIVE
              </Badge>
            )}
          </div>

          {images.length > 1 && (
            <div className="grid grid-cols-4 gap-2">
              {images.slice(1, 5).map((img, i) => (
                <div key={i} className="aspect-video rounded-lg overflow-hidden">
                  <img src={img} alt="" className="w-full h-full object-cover" />
                </div>
              ))}
            </div>
          )}

          <Card>
            <CardHeader>
              <CardTitle>Specifications</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
                {auction.bike && (
                  <>
                    <div><span className="text-muted-foreground">Make</span><p className="font-medium">{auction.bike.make}</p></div>
                    <div><span className="text-muted-foreground">Model</span><p className="font-medium">{auction.bike.model}</p></div>
                    <div><span className="text-muted-foreground">Year</span><p className="font-medium">{auction.bike.year}</p></div>
                    <div><span className="text-muted-foreground">Mileage</span><p className="font-medium">{auction.bike.mileage?.toLocaleString()} mi</p></div>
                    <div><span className="text-muted-foreground">Engine</span><p className="font-medium">{auction.bike.engine_cc} cc</p></div>
                    <div><span className="text-muted-foreground">Color</span><p className="font-medium">{auction.bike.color}</p></div>
                    <div><span className="text-muted-foreground">Condition</span><p className="font-medium">{auction.bike.condition}</p></div>
                    {auction.bike.location && (
                      <div className="flex items-center gap-1">
                        <MapPin className="h-4 w-4 text-muted-foreground" />
                        <p className="font-medium">{auction.bike.location}</p>
                      </div>
                    )}
                  </>
                )}
              </div>
              {auction.description && (
                <p className="mt-4 text-muted-foreground">{auction.description}</p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Gavel className="h-5 w-5" /> Bid History
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 max-h-64 overflow-y-auto">
                {bidHistory?.bids?.length > 0 ? (
                  bidHistory.bids.map((bid) => (
                    <motion.div
                      key={bid.id}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      className="flex items-center justify-between py-2 border-b last:border-0"
                    >
                      <div>
                        <p className="font-medium">{bid.user?.username || `User #${bid.user_id}`}</p>
                        <p className="text-xs text-muted-foreground">{formatDate(bid.created_at)}</p>
                      </div>
                      <p className="font-bold text-primary">{formatCurrency(bid.amount)}</p>
                    </motion.div>
                  ))
                ) : (
                  <p className="text-muted-foreground text-center py-4">No bids yet</p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card className="sticky top-20">
            <CardContent className="p-6 space-y-6">
              <div>
                <Badge variant="outline" className="capitalize mb-2">{auction.status}</Badge>
                <h1 className="text-2xl font-bold">{auction.title}</h1>
                <div className="flex items-center gap-2 mt-2 text-sm text-muted-foreground">
                  {connected ? (
                    <><Wifi className="h-4 w-4 text-emerald-500" /> Live updates</>
                  ) : (
                    <><WifiOff className="h-4 w-4" /> Connecting...</>
                  )}
                </div>
              </div>

              <div className="space-y-1">
                <p className="text-sm text-muted-foreground">Current Bid</p>
                <motion.p
                  key={currentBid}
                  initial={{ scale: 1.1 }}
                  animate={{ scale: 1 }}
                  className="text-4xl font-bold text-primary"
                >
                  {formatCurrency(currentBid > 0 ? currentBid : auction.starting_price)}
                </motion.p>
                <p className="text-sm text-muted-foreground">{bidCount} bids</p>
              </div>

              {auction.reserve_price && (
                <div className="flex items-center gap-2 p-3 rounded-lg bg-muted">
                  <Shield className="h-4 w-4" />
                  <span className="text-sm">
                    Reserve: {formatCurrency(auction.reserve_price)}
                    {auction.reserve_met && <span className="text-emerald-500 ml-2">Met</span>}
                  </span>
                </div>
              )}

              {isLive && (
                <div className="p-4 rounded-lg bg-red-500/10 border border-red-500/20">
                  <div className="flex items-center gap-2 text-red-500 mb-2">
                    <Clock className="h-4 w-4" />
                    <span className="text-sm font-medium">Time Remaining</span>
                  </div>
                  <div className="text-2xl font-mono font-bold">
                    {String(countdown.hours).padStart(2, '0')}:
                    {String(countdown.minutes).padStart(2, '0')}:
                    {String(countdown.seconds).padStart(2, '0')}
                  </div>
                </div>
              )}

              {isLive && user && (
                <form onSubmit={handleBid} className="space-y-3">
                  <div>
                    <p className="text-sm text-muted-foreground mb-1">Min bid: {formatCurrency(minBid)}</p>
                    <Input
                      type="number"
                      step="100"
                      min={minBid}
                      placeholder={String(minBid)}
                      value={bidAmount}
                      onChange={(e) => setBidAmount(e.target.value)}
                    />
                  </div>
                  <Button type="submit" className="w-full" size="lg" disabled={placeBid.isPending}>
                    <Gavel className="mr-2 h-4 w-4" />
                    {placeBid.isPending ? 'Placing...' : 'Place Bid'}
                  </Button>
                </form>
              )}

              {isLive && !user && (
                <Button className="w-full" size="lg" asChild>
                  <a href="/login">Sign in to bid</a>
                </Button>
              )}

              {user && (
                <Button
                  variant="outline"
                  className="w-full"
                  onClick={() => toggleWatchlist.mutate()}
                  disabled={toggleWatchlist.isPending}
                >
                  <Heart className="mr-2 h-4 w-4" /> Add to Watchlist
                </Button>
              )}

              <div className="text-xs text-muted-foreground space-y-1 pt-4 border-t">
                <p>Starts: {formatDate(auction.start_time)}</p>
                <p>Ends: {formatDate(auction.end_time)}</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}

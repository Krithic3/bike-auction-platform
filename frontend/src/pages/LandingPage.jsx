import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowRight, Shield, Zap, Users, TrendingUp } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { AuctionCard, AuctionCardSkeleton } from '@/components/auction/AuctionCard'
import api from '@/lib/api'

export default function LandingPage() {
  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: async () => {
      const { data } = await api.get('/auctions/stats')
      return data.data
    },
    retry: false,
    staleTime: 60000,
  })

  const { data: auctions, isLoading } = useQuery({
    queryKey: ['featured-auctions'],
    queryFn: async () => {
      const { data } = await api.get('/auctions?status=live&page_size=6')
      return data.data
    },
    retry: false,
    staleTime: 30000,
  })

  const statItems = [
    { label: 'Live Auctions', value: stats?.live_auctions ?? '—', icon: Zap },
    { label: 'Total Bids', value: stats?.total_bids ?? '—', icon: TrendingUp },
    { label: 'Bikes Listed', value: stats?.total_bikes ?? '—', icon: Users },
    { label: 'Completed', value: stats?.completed_auctions ?? '—', icon: Shield },
  ]

  const benefits = [
    {
      title: 'Real-Time Bidding',
      description: 'Place bids instantly with live WebSocket updates. Never miss a beat in fast-moving auctions.',
      icon: Zap,
    },
    {
      title: 'Verified Listings',
      description: 'Every motorcycle is inspected and verified. Bid with confidence on quality bikes.',
      icon: Shield,
    },
    {
      title: 'Secure Platform',
      description: 'Bank-grade security with encrypted transactions and protected user data.',
      icon: Shield,
    },
  ]

  return (
    <div>
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-primary/10 via-background to-blue-500/5" />
        <div className="container mx-auto px-4 py-24 md:py-32 relative">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="max-w-3xl"
          >
            <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight mb-6">
              Bid on Premium{' '}
              <span className="bg-gradient-to-r from-primary to-blue-600 bg-clip-text text-transparent">
                Motorcycles
              </span>{' '}
              in Real Time
            </h1>
            <p className="text-lg md:text-xl text-muted-foreground mb-8 max-w-2xl">
              Join thousands of riders on BikeBid — the modern auction platform for used motorcycles.
              Live bidding, transparent pricing, and premium bikes.
            </p>
            <div className="flex flex-wrap gap-4">
              <Button size="lg" asChild>
                <Link to="/auctions">
                  Browse Auctions <ArrowRight className="ml-2 h-4 w-4" />
                </Link>
              </Button>
              <Button size="lg" variant="outline" asChild>
                <Link to="/register">Create Free Account</Link>
              </Button>
            </div>
          </motion.div>
        </div>
      </section>

      <section className="border-y bg-muted/30">
        <div className="container mx-auto px-4 py-12">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {statItems.map((stat, i) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
                className="text-center"
              >
                <stat.icon className="h-8 w-8 mx-auto mb-2 text-primary" />
                <p className="text-3xl font-bold">{stat.value}</p>
                <p className="text-sm text-muted-foreground">{stat.label}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section className="container mx-auto px-4 py-16">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-3xl font-bold">Featured Auctions</h2>
            <p className="text-muted-foreground mt-1">Live auctions happening right now</p>
          </div>
          <Button variant="outline" asChild>
            <Link to="/auctions">View All</Link>
          </Button>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {isLoading
            ? Array.from({ length: 6 }).map((_, i) => <AuctionCardSkeleton key={i} />)
            : auctions?.length > 0
              ? auctions.map((auction) => <AuctionCard key={auction.id} auction={auction} />)
              : (
                <p className="col-span-full text-center text-muted-foreground py-12">
                  No live auctions at the moment. Check back soon!
                </p>
              )}
        </div>
      </section>

      <section className="bg-muted/30 py-16">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center mb-12">Why Choose BikeBid?</h2>
          <div className="grid md:grid-cols-3 gap-8">
            {benefits.map((benefit, i) => (
              <motion.div
                key={benefit.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
              >
                <Card className="h-full">
                  <CardContent className="p-6 space-y-4">
                    <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center">
                      <benefit.icon className="h-6 w-6 text-primary" />
                    </div>
                    <h3 className="text-xl font-semibold">{benefit.title}</h3>
                    <p className="text-muted-foreground">{benefit.description}</p>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section className="container mx-auto px-4 py-20 text-center">
        <h2 className="text-3xl font-bold mb-4">Ready to Start Bidding?</h2>
        <p className="text-muted-foreground mb-8 max-w-xl mx-auto">
          Create your free account today and join the next live motorcycle auction.
        </p>
        <Button size="lg" asChild>
          <Link to="/register">Get Started Free</Link>
        </Button>
      </section>
    </div>
  )
}

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { BarChart3, Bike, Gavel, Plus, Users } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/components/ui/toast'
import api, { getErrorMessage } from '@/lib/api'
import { formatCurrency } from '@/lib/utils'

const adminTabs = [
  { key: 'dashboard', label: 'Dashboard', icon: BarChart3 },
  { key: 'auctions', label: 'Auctions', icon: Gavel },
  { key: 'bikes', label: 'Bikes', icon: Bike },
  { key: 'users', label: 'Users', icon: Users },
  { key: 'create-auction', label: 'Create Auction', icon: Plus },
  { key: 'create-bike', label: 'Add Bike', icon: Plus },
]

export default function AdminDashboard() {
  const [tab, setTab] = useState('dashboard')
  const { toast } = useToast()
  const queryClient = useQueryClient()

  const { data: analytics } = useQuery({
    queryKey: ['analytics'],
    queryFn: async () => {
      const { data } = await api.get('/auctions/analytics')
      return data.data
    },
  })

  const { data: auctions } = useQuery({
    queryKey: ['admin-auctions'],
    queryFn: async () => {
      const { data } = await api.get('/auctions?page_size=50')
      return data.data
    },
    enabled: tab === 'auctions',
  })

  const { data: bikes } = useQuery({
    queryKey: ['admin-bikes'],
    queryFn: async () => {
      const { data } = await api.get('/bikes?page_size=50')
      return data.data
    },
    enabled: ['bikes', 'create-auction'].includes(tab),
  })

  const { data: users } = useQuery({
    queryKey: ['admin-users'],
    queryFn: async () => {
      const { data } = await api.get('/users?page_size=50')
      return data.data
    },
    enabled: tab === 'users',
  })

  const startAuction = useMutation({
    mutationFn: (id) => api.post(`/auctions/${id}/start`),
    onSuccess: () => {
      toast({ title: 'Auction started' })
      queryClient.invalidateQueries({ queryKey: ['admin-auctions'] })
    },
    onError: (e) => toast({ title: 'Error', description: getErrorMessage(e), variant: 'destructive' }),
  })

  const endAuction = useMutation({
    mutationFn: (id) => api.post(`/auctions/${id}/end`),
    onSuccess: () => {
      toast({ title: 'Auction ended' })
      queryClient.invalidateQueries({ queryKey: ['admin-auctions'] })
    },
    onError: (e) => toast({ title: 'Error', description: getErrorMessage(e), variant: 'destructive' }),
  })

  const bikeForm = useForm()
  const auctionForm = useForm()

  const createBike = useMutation({
    mutationFn: (data) => api.post('/bikes', { ...data, year: Number(data.year), mileage: Number(data.mileage), engine_cc: Number(data.engine_cc), images: data.images ? [data.images] : [] }),
    onSuccess: () => {
      toast({ title: 'Bike created' })
      bikeForm.reset()
      queryClient.invalidateQueries({ queryKey: ['admin-bikes'] })
      setTab('bikes')
    },
    onError: (e) => toast({ title: 'Error', description: getErrorMessage(e), variant: 'destructive' }),
  })

  const createAuction = useMutation({
    mutationFn: (data) => api.post('/auctions', {
      ...data,
      bike_id: Number(data.bike_id),
      starting_price: Number(data.starting_price),
      reserve_price: data.reserve_price ? Number(data.reserve_price) : null,
      min_bid_increment: Number(data.min_bid_increment || 100),
    }),
    onSuccess: () => {
      toast({ title: 'Auction created' })
      auctionForm.reset()
      queryClient.invalidateQueries({ queryKey: ['admin-auctions'] })
      setTab('auctions')
    },
    onError: (e) => toast({ title: 'Error', description: getErrorMessage(e), variant: 'destructive' }),
  })

  const statCards = analytics ? [
    { label: 'Total Auctions', value: analytics.total_auctions },
    { label: 'Live', value: analytics.live_auctions },
    { label: 'Completed', value: analytics.completed_auctions },
    { label: 'Total Bids', value: analytics.total_bids },
    { label: 'Revenue', value: formatCurrency(analytics.total_revenue) },
    { label: 'Avg Bid', value: formatCurrency(analytics.average_bid_amount) },
  ] : []

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-8">Admin Dashboard</h1>

      <div className="flex flex-wrap gap-2 mb-8">
        {adminTabs.map((t) => (
          <Button key={t.key} variant={tab === t.key ? 'default' : 'outline'} onClick={() => setTab(t.key)} className="gap-2">
            <t.icon className="h-4 w-4" />{t.label}
          </Button>
        ))}
      </div>

      {tab === 'dashboard' && (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          {statCards.map((s) => (
            <Card key={s.label}>
              <CardContent className="p-4 text-center">
                <p className="text-2xl font-bold">{s.value}</p>
                <p className="text-sm text-muted-foreground">{s.label}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {tab === 'auctions' && (
        <Card>
          <CardContent className="p-0 divide-y">
            {auctions?.map((a) => (
              <div key={a.id} className="flex items-center justify-between p-4">
                <div>
                  <p className="font-medium">{a.title}</p>
                  <Badge variant="outline" className="capitalize mt-1">{a.status}</Badge>
                </div>
                <div className="flex gap-2">
                  {a.status === 'scheduled' && (
                    <Button size="sm" onClick={() => startAuction.mutate(a.id)}>Start</Button>
                  )}
                  {a.status === 'live' && (
                    <Button size="sm" variant="destructive" onClick={() => endAuction.mutate(a.id)}>End</Button>
                  )}
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {tab === 'bikes' && (
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {bikes?.map((bike) => (
            <Card key={bike.id}>
              <CardContent className="p-4">
                <p className="font-medium">{bike.year} {bike.make} {bike.model}</p>
                <p className="text-sm text-muted-foreground">{bike.mileage?.toLocaleString()} mi · {bike.engine_cc}cc</p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {tab === 'users' && (
        <Card>
          <CardContent className="p-0 divide-y">
            {users?.map((u) => (
              <div key={u.id} className="flex items-center justify-between p-4">
                <div>
                  <p className="font-medium">{u.username}</p>
                  <p className="text-sm text-muted-foreground">{u.email}</p>
                </div>
                <Badge className="capitalize">{u.role}</Badge>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {tab === 'create-bike' && (
        <Card className="max-w-lg">
          <CardHeader><CardTitle>Add New Bike</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={bikeForm.handleSubmit((d) => createBike.mutate(d))} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div><Label>Make</Label><Input {...bikeForm.register('make', { required: true })} /></div>
                <div><Label>Model</Label><Input {...bikeForm.register('model', { required: true })} /></div>
                <div><Label>Year</Label><Input type="number" {...bikeForm.register('year', { required: true })} /></div>
                <div><Label>Mileage</Label><Input type="number" {...bikeForm.register('mileage', { required: true })} /></div>
                <div><Label>Engine CC</Label><Input type="number" {...bikeForm.register('engine_cc', { required: true })} /></div>
                <div><Label>Color</Label><Input {...bikeForm.register('color', { required: true })} /></div>
              </div>
              <div><Label>Condition</Label><Input {...bikeForm.register('condition', { required: true })} /></div>
              <div><Label>Location</Label><Input {...bikeForm.register('location')} /></div>
              <div><Label>Image URL</Label><Input {...bikeForm.register('images')} /></div>
              <div><Label>Description</Label><Input {...bikeForm.register('description')} /></div>
              <Button type="submit" disabled={createBike.isPending}>Create Bike</Button>
            </form>
          </CardContent>
        </Card>
      )}

      {tab === 'create-auction' && (
        <Card className="max-w-lg">
          <CardHeader><CardTitle>Create Auction</CardTitle></CardHeader>
          <CardContent>
            <form onSubmit={auctionForm.handleSubmit((d) => createAuction.mutate(d))} className="space-y-4">
              <div>
                <Label>Bike</Label>
                <select className="flex h-10 w-full rounded-md border border-input bg-background px-3 text-sm" {...auctionForm.register('bike_id', { required: true })}>
                  <option value="">Select bike</option>
                  {bikes?.map((b) => (
                    <option key={b.id} value={b.id}>{b.year} {b.make} {b.model}</option>
                  ))}
                </select>
              </div>
              <div><Label>Title</Label><Input {...auctionForm.register('title', { required: true })} /></div>
              <div className="grid grid-cols-2 gap-4">
                <div><Label>Starting Price</Label><Input type="number" {...auctionForm.register('starting_price', { required: true })} /></div>
                <div><Label>Reserve Price</Label><Input type="number" {...auctionForm.register('reserve_price')} /></div>
              </div>
              <div><Label>Min Bid Increment</Label><Input type="number" defaultValue={100} {...auctionForm.register('min_bid_increment')} /></div>
              <div><Label>Start Time</Label><Input type="datetime-local" {...auctionForm.register('start_time', { required: true })} /></div>
              <div><Label>End Time</Label><Input type="datetime-local" {...auctionForm.register('end_time', { required: true })} /></div>
              <div><Label>Description</Label><Input {...auctionForm.register('description')} /></div>
              <Button type="submit" disabled={createAuction.isPending}>Create Auction</Button>
            </form>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

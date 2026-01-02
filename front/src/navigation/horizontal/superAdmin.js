export default [
    { heading: 'Main' },
    {
      title: 'Dashboard',
      icon: { icon: 'tabler-command' },
      to: 'superAdmin-dashboard',
      action: 'read',
      subject: 'AclDemo',
    },
    {
      title: 'Service Providers',
      icon: { icon: 'tabler-command' },
      to: 'superAdmin-mainUsers',
      action: 'read',
      subject: 'AclDemo',
    },
    {
      title: 'Bookings',
      icon: { icon: 'tabler-command' },
      to: 'superAdmin-serviceBookings',
      action: 'read',
      subject: 'AclDemo',
    },
    {
        title: 'Orders',
        icon: { icon: 'tabler-command' },
        to: 'superAdmin-orders',
        action: 'read',
        subject: 'AclDemo',
      },
  ]
import { ref } from 'vue'

const userData=JSON.parse(localStorage.getItem('userData'))

const services = ref([])

// services.value=userData.services

const sidebarItems = services.value.map(service => {
  return {
    title: service.name.charAt(0).toUpperCase() + service.name.slice(1), // Capitalize first letter
    to: `dashboards-${service.name}`, // Assuming your routes follow this pattern
  }
})

export default [
  {
    title: 'Dashboards',
    icon: { icon: 'tabler-smart-home' },
    children: [

      {
        title: 'Analytics',
        icon: { icon: 'tabler-smart-home' },
        to: { name: 'company-dashboards-analytics' },
      },
     
      ...sidebarItems, // Spread the dynamically generated sidebar items here
    ],
    badgeContent: '3',
    badgeClass: 'bg-primary',
  },
]



// export default [
//   {
//     title: 'Dashboards',
//     icon: { icon: 'tabler-smart-home' },
//     children: [
//       {
//         title: 'Analytics',
//         to: 'dashboards-analytics',
//       },
//       {
//         title: 'eCommerce',
//         to: 'dashboards-ecommerce',
//       },
//       {
//         title: 'CRM',
//         to: 'dashboards-crm',
//       },
//       {
//         title: 'Map',
//         to: 'dashboards-GoogleMap',
        
//       },
//       {
//         title: 'Clinic',
//         to: 'dashboards-clinic',
       
//       },
//       {
//         title: 'Pharmacy',
//         to: 'dashboards-pharmacy',
      
//       },
//       {
//         title: 'Diagnostics',
//         to: 'dashboards-diagnostics',
       
//       },
//       {
//         title: 'Grooming',
//         to: 'dashboards-grooming',
       
//       },
//       {
//         title: 'Store',
//         to: 'dashboards-store',
        
//       },
//     ],
//     badgeContent: '3',
//     badgeClass: 'bg-primary',
//   },
// ]


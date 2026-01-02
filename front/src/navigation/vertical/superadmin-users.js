import appConfig from "@/services/appConfig";

export default [
  { heading: "Manage Clients" },
  {
    title: "Clients",
    icon: { icon: "tabler-users-group" },
    to: "superAdmin-mainUsers",
  },
  {
    title: "Client Employees",
    icon: { icon: "tabler-briefcase" },
    to: {
      name: "superAdmin-employees",
      query: { userId: appConfig.USER_ID },
    },
  },
  {
    title: "Client Bookings",
    icon: { icon: "tabler-layout-list" },
    to: "superAdmin-serviceBookings",
  },
  { heading: 'Manage Customers'},
  {
    title: "Owners & Pets",
    icon: { icon: "tabler-briefcase" },
    to: {
      name: "superAdmin-ownersAndPets",
      query: { userId: appConfig.USER_ID },
    },
  },
    {
    title: 'Default',
    icon: {icon: 'tabler-playlist-add', color: 'primary'},
    children: [
      {
        title: 'Pet Types & Breeds',
        value: 'petTypes',
        icon: { icon: 'tabler-square-plus' },
        to: {
          name: 'superAdmin-default-DynamicPetSpecies',
        },
      },
    ],    
  }
];

import appConfig from "@/services/appConfig";

export default [
//   { heading: 'Dashboard' },
  {
    title: 'Dashboard',
    value: 'dashboard',
    icon: { icon: 'tabler-playlist-add' },
    to: {
      name: 'serviceProvider-subuser-dashboards',
      query: { userId: appConfig.USER_ID },
    },
  },
  {
    title: 'Calender',
    value: 'calender',
    icon: { icon: 'tabler-playlist-add' },
    to: {
      name: 'serviceProvider-subuser-calender',
      query: { userId: appConfig.USER_ID },
    },
  },
];

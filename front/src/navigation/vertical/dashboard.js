import appConfig from "@/services/appConfig";

const userData = JSON.parse(localStorage.getItem("userData"));
const userRole = appConfig.user_role || userData.user_role;

export default [
  {
    title: "Dashboards",
    icon: { icon: "tabler-smart-home" },
    children: [
      {
        title: "Analytics",
        icon: { icon: "tabler-chart-bar-popular", },
        to: {
          name: "serviceProvider-dashboards-analytics",
          query: { userId: appConfig.USER_ID },
        },
      },
      // userRole === 'company' || userRole === 'individual' || userRole === 'subuser' ? {
      //   title: "Calender",
      //   icon: { icon: "tabler-calendar-month", },
      //   to: {
      //     name: "apps-calendar",
      //     query: { userId: appConfig.USER_ID },
      //   },
      // } : '',
    ],
    badgeContent: "",
    badgeClass: "bg-primary",
  },
];

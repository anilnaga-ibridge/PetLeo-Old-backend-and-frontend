import appConfig from "@/services/appConfig";

export default  [ 
  { heading: "Support Team" },
  {
    title: "Tickets",
    icon: { icon: "tabler-briefcase" },
    to: {
      name: "superAdmin-supportTeam",
      query: { userId: appConfig.USER_ID },
    },
  },
] ;

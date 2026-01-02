import appConfig from "@/services/appConfig";

export default  [ 
  { heading: "Help" },
  {
    title: "Support",
    icon: { icon: "tabler-briefcase"},
    to: {
      name: "pages-supportAndTicket",
      query: { userId: appConfig.USER_ID },
    },
  },
  {
    title: "Raise a Ticket",
    icon: { icon: "tabler-briefcase"},
    to: {
      name: "Help-supportAndTicket",
      query: { userId: appConfig.USER_ID },
    },
  },
] ;

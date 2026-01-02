import appConfig from "@/services/appConfig";

const userData = JSON.parse(localStorage.getItem("userData"));
const userRole = appConfig.user_role || userData?.user_role;

const menu = [];

// menu.push({
//   heading: "Calendar",
// });

if (userRole === "company" || userRole === "individual" || userRole === "subuser") {
  menu.push({
    title: "Bookings",
    icon: { icon: "tabler-calendar-month"},
    to: {
      name: "apps-calendar",
      query: { userId: appConfig.USER_ID },
    },
    badgeContent: "",
    badgeClass: "bg-primary",
  });
}

export default menu;

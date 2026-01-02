// import apps from './apps'
// import charts from './charts'
// import dashboard from './dashboard'
// import forms from './forms'
// import misc from './misc'
// import pages from './pages'
// import tables from './tables'
// import uiElements from './ui-elements'

// export default [...dashboard, ...apps, ...pages, ...uiElements, ...forms, ...tables, ...charts, ...misc]

import appConfig from "@/services/appConfig";
import apps from "./apps";
import categories from "./create/categories";
import roles from "./create/roles";
import dashboard from "./dashboard";
import pages from "./pages";
import services from "./services";
import settings from "./settings";
import superAdmin from "./superAdmin";
import users from "./users";

const userData = JSON.parse(localStorage.getItem("userData"));
const userRole = appConfig.user_role || userData.user_role;

const horizontalRoutes = ref([]);


if (userRole === "superAdmin") {
  horizontalRoutes.value = [
    ...superAdmin,
    ...services,
    ...roles,
    ...settings,
    ...users,
  ];
} else if (userRole === "admin") {
  horizontalRoutes.value = [
    ...dashboard,
    ...pages,
    ...apps,
    ...services,
    ...categories,
    ...settings,
  ];
} else if (userRole === "subuser") {
  horizontalRoutes.value = [...dashboard, ...pages, ...apps];
} else if (userRole === "serviceProvider") {
  horizontalRoutes.value = [...services];
} else if (userRole === "company") {
  horizontalRoutes.value = [...dashboard, ...services, ...settings, ...users];
}

export default horizontalRoutes.value;

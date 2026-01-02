// import appConfig from "@/services/appConfig";
// import appAndPages from "./app-and-pages";
// import vet from "./create/vet";
// import roles from "./create/roles";
// import dashboard from "./dashboard";
// import settings from "./settings";
// import services from "./services";
// import superAdmin from "./superAdmin";
// import users from "./users";
// import superadminUsers from "./superadmin-users";
// import supportAndTicket from "./supportAndTicket";
// import SupportTeam from "./supportTeam";
// import subuser from './subuser'
// import DynamicService from './create/services'

// const userData = JSON.parse(localStorage.getItem("userData"));
// const userRole = appConfig.user_role || userData.user_role;

// const verticalRoutes = ref([]);
// console.log('userRole',userRole);

// if (userRole === "superAdmin") {
//   verticalRoutes.value = [
//     ...superAdmin,
//     // ...services,
//   // ...users,
//     ...vet,
//     ...roles,
//     ...superadminUsers,
//     ...SupportTeam,
//     ...DynamicService,
//   ];
// }  else if (userRole === "company" || userRole === "individual") {
//   verticalRoutes.value = [...dashboard, ...services, ...settings.menuItems, ...users.menuItems,...supportAndTicket];
// }  else if (userRole === "subuser") {
//   verticalRoutes.value = [
//     ...subuser,
//   ]
// }

// export default verticalRoutes.value;

import { computed } from "vue";
import appConfig from "@/services/appConfig";
import vet from "./create/vet";
import roles from "./create/plans";
import dashboard from "./dashboard";
import settingsStore from "./settings"; // Import the settings store
import services from "./services";
import superAdmin from "./superAdmin";
import users from "./users";
import superadminUsers from "./superadmin-users";
import supportAndTicket from "./supportAndTicket";
import SupportTeam from "./supportTeam";
import calendar from './calendar'

const userData = JSON.parse(localStorage.getItem("userData"));
const userRole = appConfig.user_role || userData.user_role;

// Use computed property to reactively update navigation
const verticalRoutes = computed(() => {
  if (userRole === "superAdmin") {
    return [
      ...superAdmin,
      ...roles,
      ...superadminUsers,
      ...vet,
      // ...SupportTeam,
      // ...DynamicService,
      
    ];
  }else if (userRole === "company" || userRole === "individual") {
  // console.log('...services,...services,', ...services);

  let finalList = [
    ...dashboard,
    ...calendar,
    ...services,
    ...settingsStore.menuItems,
    // ...supportAndTicket,
  ];

  // Check if services is not empty and contains "veterinary"
  const hasVeterinary = Array.isArray(services) && services.some(service => service.value === "veterinary");

  if (hasVeterinary) {
    finalList.push(...vet);
  }

  if (userRole === "company") {
    finalList.push(...users.menuItems);
  }

  // finalList.push(...supportAndTicket);
  return finalList;
}
else if(userRole === 'subuser'){
 let finalList=[ 
      ...dashboard,
      ...services,
      ...vet,
      ...settingsStore.menuItems, 
      // ...supportAndTicket,
    ]
    return finalList;
  }
  
  else if (userRole === 'boarder' || userRole === 'dayCaretaker' || userRole === 'groomer' || userRole === 'petSitter' || 
    userRole === 'petStore' || userRole === 'training' || userRole === 'veterinarian' || userRole === 'walker') {
    return [
      // ...subuser,
      ...dashboard,
      ...services,
      ...settingsStore.menuItems, // Reactively update based on settingsStore
      userRole === 'company' ? users.menuItems : null,
      // ...supportAndTicket,
      // ...vet,
    ];
  } else {
    return [];
  }
});


export default verticalRoutes;

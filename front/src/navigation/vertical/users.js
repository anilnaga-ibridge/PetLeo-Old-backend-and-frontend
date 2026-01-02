// import appConfig from "@/services/appConfig";

// export default  [
//   { heading: "Users" },
//   {
//     title: "Employees",
//     icon: { icon: "tabler-briefcase" },
//     to: {
//       name: "users-Employees",
//       query: { userId: appConfig.USER_ID },
//     },
//   },

//   {
//     title: "Owners And Pets",
//     icon: { icon: "tabler-paw" },
//     to: {
//       name: "users-OwnersAndPets",
//       query: { userId: appConfig.USER_ID },
//     },
//   },

//   {
//     title: "Order Reviews",
//     icon: { icon: "tabler-carambola" },
//     to: {
//       name: "users-OrderReviews",
//       query: { userId: appConfig.USER_ID },
//     },
//   },

// ] ;

import { FindAndFetchUserPlans } from "@/apiServices/plans/api";
import appConfig from "@/services/appConfig";
import { reactive } from "vue";

// Create a reactive store
const users = reactive({
  apiResponse: null,
  hasSettings: false,
  menuItems: [],
});

// Function to fetch user plans and update the store
const fetchUserDataWithUserPlan = async () => {
  try {
    const response = await FindAndFetchUserPlans(appConfig.USER_ID);

    if (response.status === 201 || response.status === 200) {
      users.apiResponse = response.data;

      users.hasSettings =
        Array.isArray(response.data.services) &&
        response.data.services.length > 0;
      // Update menu dynamically
      users.menuItems = users.hasSettings
        ? [
            { heading: "Manage" },
            {
              title: "Staff Roles",
              icon: { icon: "tabler-users-group" },
              to: {
                name: "serviceProvider-staff-CompanyStaffRolesAndPermission",
                query: { userId: appConfig.USER_ID },
              },
            },
            {
              title: "Employees",
              icon: { icon: "tabler-users" },
              to: {
                name: "users-Employees",
                query: { userId: appConfig.USER_ID },
              },
            },
            {
              title: "Owners And Pets",
              icon: { icon: "tabler-paw" },
              to: {
                name: "users-OwnersAndPets",
                query: { userId: appConfig.USER_ID },
              },
            },
          ]
        : [];
    }
  } catch (error) {
    console.log("Error fetching user plan:", error);
  }
};

// Call the function immediately to load data
if ( appConfig.user_role !== null && appConfig.user_role !== "superAdmin") {
  // console.log('appConfig.user_role: jjjjj', appConfig.user_role);
  
  await fetchUserDataWithUserPlan();
} 

export default users;

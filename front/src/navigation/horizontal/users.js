import { FindAndFetchUserPlans } from "@/apiServices/plans/api";
import appConfig from "@/services/appConfig";

const apiResponse = ref(null);
const hasSettings = ref(false)

const fetchUserDataWithUserPlan = async () => {
  try {
    const response = await FindAndFetchUserPlans(appConfig.USER_ID)
    if (response.status === 200) {
      apiResponse.value = response.data;

      hasSettings.value =
        Array.isArray(apiResponse.value.services) &&
        apiResponse.value.services.length > 0;

    }
  } catch (error) {
    console.log(error);
  }
}
fetchUserDataWithUserPlan();

const menuItems = computed(() => {
  return hasSettings ? [{
    title: "Users",
    children: [
      {
        title: "Employees",
        icon: { icon: "tabler-briefcase" },
        to: {
          name: "users-Employees",
          query: { userId: appConfig.USER_ID },
        },
      },
      // {
      //   title: "Employee Request List",
      //   icon: { icon: "tabler-briefcase" },
      //   to: {
      //     name: "users-EmployeeRequestList",
      //     query: { userId: appConfig.USER_ID },
      //   },
      // },
      {
        title: "Owners And Pets",
        icon: { icon: "tabler-paw" },
        to: {
          name: "users-OwnersAndPets",
          query: { userId: appConfig.USER_ID },
        },
      },
      // {
      //   title: "Reviews",
      //   icon: { icon: "tabler-carambola" },
      //   to: {
      //     name: "users-Reviews",
      //     query: { userId: appConfig.USER_ID },
      //   },
      // },
      // {
      //   title: "Order Reviews",
      //   icon: { icon: "tabler-carambola" },
      //   to: {
      //     name: "users-OrderReviews",
      //     query: { userId: appConfig.USER_ID },
      //   },
      // },
    ],
  }] : []
  })
export default () => menuItems.value;

// export default hasSettings ? [{
//   title: "Users",
//   children: [
//     {
//       title: "Employees",
//       icon: { icon: "tabler-briefcase" },
//       to: {
//         name: "users-Employees",
//         query: { userId: appConfig.USER_ID },
//       },
//     },
//     // {
//     //   title: "Employee Request List",
//     //   icon: { icon: "tabler-briefcase" },
//     //   to: {
//     //     name: "users-EmployeeRequestList",
//     //     query: { userId: appConfig.USER_ID },
//     //   },
//     // },
//     {
//       title: "Owners And Pets",
//       icon: { icon: "tabler-paw" },
//       to: {
//         name: "users-OwnersAndPets",
//         query: { userId: appConfig.USER_ID },
//       },
//     },
//     // {
//     //   title: "Reviews",
//     //   icon: { icon: "tabler-carambola" },
//     //   to: {
//     //     name: "users-Reviews",
//     //     query: { userId: appConfig.USER_ID },
//     //   },
//     // },
//     // {
//     //   title: "Order Reviews",
//     //   icon: { icon: "tabler-carambola" },
//     //   to: {
//     //     name: "users-OrderReviews",
//     //     query: { userId: appConfig.USER_ID },
//     //   },
//     // },
//   ],
// }] : []

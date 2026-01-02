import { FindAndFetchUserPlans } from "@/apiServices/plans/api";
import appConfig from "@/services/appConfig";
import { reactive } from "vue";

// Create a reactive store
const settingsStore = reactive({
  apiResponse: null,
  hasSettings: false,
  menuItems: [],
});


// Function to fetch user plans and update the store
const fetchUserDataWithUserPlan = async () => {
  try {
    const response = await FindAndFetchUserPlans(appConfig.USER_ID);

    if (response.status === 201 || response.status === 200) {
      
      settingsStore.apiResponse = response.data;
      settingsStore.hasSettings =
        Array.isArray(response.data.services) &&
        response.data.services.length > 0;

      // Update menu dynamically
      settingsStore.menuItems = settingsStore.hasSettings == true
        ? [
            { heading: "Configure" },
            {
              title: "Service Settings",
              value: "setting",
              icon: { icon: "tabler-settings-filled"},
              to: { name: "settings", query: { userId: appConfig.USER_ID } },
            },
          ]
        : [];
    }
  } catch (error) {
    console.log("Error fetching user plan:", error);
  }
};

// Call the function immediately to load data
if (appConfig.user_role !== null && appConfig.user_role !== undefined && appConfig.user_role !== "superAdmin" && appConfig.user_role !== "subuser") {
  fetchUserDataWithUserPlan();
}
export default settingsStore;

// import { FindAndFetchUserPlans } from "@/apiServices/plans/api";
// import appConfig from "@/services/appConfig";
// import { ref, computed } from "vue";

// const apiResponse = ref(null);
// const hasSettings = ref(false);

// const fetchUserDataWithUserPlan = async () => {
//   try {
//     const response = await FindAndFetchUserPlans(appConfig.USER_ID);

//     if (response.status === 201 || response.status === 200) {
//       apiResponse.value = response.data;

//       hasSettings.value =
//         Array.isArray(apiResponse.value.services) &&
//         apiResponse.value.services.length > 0;

//         console.log('hasSettings.value',hasSettings.value);
        
//     }
//   } catch (error) {
//     console.log("Error fetching user plan:", error);
//   }
// };

// // Call the function on module load
// fetchUserDataWithUserPlan();

// // Computed menu items based on `hasSettings`
// const menuItems = computed(() => {
//   console.log('kkk');
  
//   return hasSettings.value
//     ? [
//         { heading: "Configure" },
//         {
//           title: "Service Settings",
//           value: "setting",
//           icon: { icon: "tabler-settings-filled" },
//           to: { name: "settings", query: { userId: appConfig.USER_ID } },
//         },
//       ]
//     : [];
// });

// export default () => menuItems.value;

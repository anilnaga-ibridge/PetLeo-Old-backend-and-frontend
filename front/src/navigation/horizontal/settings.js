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

// Computed menu items based on `hasSettings`
const menuItems = computed(() => {
  return hasSettings
    ? [
        { heading: "Configure" },
        {
          title: "Service Settings",
          value: "setting",
          icon: { icon: "tabler-settings-filled" },
          to: { name: "settings", query: { userId: appConfig.USER_ID } },
        },
      ]
    : [];
});

export default () => menuItems.value;


// export default  hasSettings ? [
//   { heading: 'Profile' },
//   {
//         title: 'Settings',
//         icon: { icon: 'tabler-settings-filled' },
//         to: {name: 'pages-settings-index', query: { userId: appConfig.USER_ID }},
//       },
// ] : []
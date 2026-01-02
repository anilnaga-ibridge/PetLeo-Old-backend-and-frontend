import { FindAndFetchUserPlans } from "@/apiServices/plans/api";
import appConfig from "@/services/appConfig";
import axios from "axios";

// Get the user data from localStorage
// const userData.value = JSON.parse(localStorage.getItem("userData.value"));
const userData = ref();
// Get token from storage
let accessToken;

const rawToken = localStorage.getItem('accessToken');

if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
    accessToken = JSON.parse(rawToken);

} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}

const fetchUserDataWithUserPlan = async () => {
  try {
    const response = await FindAndFetchUserPlans(appConfig.USER_ID);

    if (response.status === 200 || response.status === 201) {
      
      userData.value = response.data;
      // appConfig.SERVICE_COUNT = userData.value.services?.length > 0 ? true : false;
    }
  } catch (error) {
    console.log(error);
  }
};

const fetchUserDataServicesForServiceProvider = async () => {
  try {
    const response = await axios.post(
      `/api/auth/SuperAdmin/staff/rolesAndPermissions/fetchByRoleId/?role_id=${appConfig.role_id}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json"
        }
      }
    );

    if (response.status === 200) {
      userData.value = response.data?.response_data;
      console.log('userData.value sub',userData.value);
      
    }
  } catch (error) {}
};

if (appConfig.user_role !== null && appConfig.user_role !== undefined && appConfig.user_role !== "superAdmin" && appConfig.user_role !== "subuser") {
  await fetchUserDataWithUserPlan();
} else if (appConfig.user_role == "subuser") {
  await fetchUserDataServicesForServiceProvider();
} else {
  const data = JSON.parse(localStorage.getItem("userData"));
  userData.value = data;
}

// Get role_permissions or fallback to appConfig
const userAccessiblerolesAndPermissions = userData.value
  ? userData.value.services
  : appConfig.userRolesAndPermissions
  ? appConfig.userRolesAndPermissions
  : [];


// Helper function to check if the user has permission to access a service
const hasPermission = (permissions) => {
  // Check if any of the permissions is true

  if (permissions == null || permissions == undefined) {
    return false;
  }

  return (
    permissions.create === true ||
    permissions.delete === true ||
    permissions.edit === true ||
    permissions.viewGlobally === true ||
    permissions.viewOnly === true
  );
};

// Filtered menu construction
const menu = [
  { heading: "Services" },
  {
    title: "Boarding",
    value: "boarding",
    icon: { icon: "tabler-home-infinity" , color: 'primary'},
    children: [
      {
        title: "Boarding Bookings",
        value: "boardingBookings",
        to: { name: "services-Boarding-boardingBookings" },
        icon: { icon: "tabler-list" },
      },
      {
        title: "Boarders List",
        value: "boarderList",
        to: { name: "services-Boarding-boarderList" },
        icon: { icon: "tabler-briefcase" },
      },
      {
        title: "Facility List",
        value: "boardingFacilityList",
        to: { name: "services-Boarding-facilityList" },
        icon: { icon: "tabler-list-details" },
      },
    ],
  },
  {
    title: "Veterinary",
    value: "veterinary",
    icon: { icon: "tabler-building-hospital" , color: 'primary'},
    children: [
      {
        title: "Veterinary Bookings",
        value: "veterinaryBookings",
        to: { name: "services-Veterinary-veterinaryBookings" },
        icon: { icon: "tabler-list" },
      },
      {
        title: "Veterinarian List",
        value: "veterinarianList",
        to: { name: "services-Veterinary-veterinarianList" },
        icon: { icon: "tabler-briefcase" },
      },
      {
        title: "Category List",
        value: "vetCategoryList",
        to: { name: "services-Veterinary-categoryList" },
        icon: { icon: "tabler-list" },
      },
      {
        title: "Service List",
        value: "vetServiceList",
        to: { name: "services-Veterinary-serviceList" },
        icon: { icon: "tabler-list-details" },
      },
    ],
  },
  {
    title: "Grooming",
    value: "grooming",
    icon: { icon: "tabler-cut" || "tabler-scissors" , color: 'primary'},
    children: [
      {
        title: "Grooming Bookings",
        value: "groomingBookings",
        to: { name: "services-Grooming-groomingBookings" },
        icon: { icon: "tabler-list" },
      },
      {
        title: "Groomer List",
        value: "groomerList",
        to: { name: "services-Grooming-groomerList" },
        icon: { icon: "tabler-briefcase" },
      },
      {
        title: "Category List",
        value: "groomingCategoryList",
        to: { name: "services-Grooming-categoryList" },
        icon: { icon: "tabler-list" },
      },
      {
        title: "Service List",
        value: "groomingServiceList",
        to: { name: "services-Grooming-serviceList" },
        icon: { icon: "tabler-list-details" },
      },
    ],
  },
  {
    title: "Training",
    value: "training",
    icon: { icon: "tabler-award" , color: 'primary'},
    children: [
      {
        title: "Training Bookings",
        value: "trainingBookings",
        to: { name: "services-Training-trainingBookings" },
        icon: { icon: "tabler-list" },
      },
      {
        title: "Trainer List",
        value: "trainerList",
        to: { name: "services-Training-trainerList" },
        icon: { icon: "tabler-briefcase" },
      },
      {
        title: "Training Service List",
        value: "trainingServiceList",
        to: { name: "services-Training-trainingServiceList" },
        icon: { icon: "tabler-list-details" },
      },
    ],
  },
  {
    title: "Walking",
    value: "walking",
    icon: { icon: "tabler-walk" , color: 'primary'},
    children: [
      {
        title: "Walking Bookings",
        value: "walkingBookings",
        to: { name: "services-Walking-walkingBookings" },
        icon: { icon: "tabler-list" },
      },
      // { title: 'Booking Request', value: 'walkerList', to: { name: 'services-Walking-bookingRequest' }, icon: { icon: 'tabler-list' } },
      {
        title: "Walker List",
        value: "walkerList",
        to: { name: "services-Walking-walkerList" },
        icon: { icon: "tabler-briefcase" },
      },
      {
        title: "Duration List",
        value: "durationList",
        to: { name: "services-Walking-durationList" },
        icon: { icon: "tabler-list-details" },
      },
    ],
  },
  {
    title: "Daycare",
    value: "daycare",
    icon: { icon: "tabler-home-heart", color: 'primary' },
    children: [
      {
        title: "Daycare Bookings",
        value: "daycareBookings",
        to: { name: "services-Daycare-daycareBookings" },
        icon: { icon: "tabler-list" },
      },
      {
        title: "Day Care taker List",
        value: "daycareTakerList",
        to: { name: "services-Daycare-dayCareTakerList" },
        icon: { icon: "tabler-briefcase" },
      },
    ],
  },
  {
    title: "Pet Sitter",
    value: "petsitting",
    // value: 'pet_sitter_list',
    icon: { icon: "tabler-briefcase", color: 'primary' },
    // to: { name: 'services-petSitterList' },
    children: [
      {
        title: "Pet Sitter List",
        value: "petSittersList",
        to: { name: "services-petSitterList" },
        icon: { icon: "tabler-list" },
      },
    ],
  },
  {
    title: "Pet Store",
    value: "petstore",
    // title: 'pet_store_list', value: '',
    icon: { icon: "tabler-briefcase", color: 'primary' },
    // to: { name: 'services-petStoreList' },
    children: [
      {
        title: "Pet Store List",
        value: "petStoreList",
        to: { name: "services-petStoreList" },
        icon: { icon: "tabler-list" },
      },
    ],
  },
];

const filteredChildren = ref([]);
let finalList = [];

const condition = () => {
  if (userData.value) {
    if (
      userData.value.user_role != "superAdmin" &&
      userAccessiblerolesAndPermissions
    ) {
      menu.forEach((menu) => {
        if (menu.children) {
          filteredChildren.value = menu.children
            .map((child) => {
              const userPermission = userAccessiblerolesAndPermissions.find(
                (permission) => permission.value === child.value
              );
              if (
                userPermission &&
                hasPermission(userPermission.permissions[0])
              ) {
                const updatedChild = {
                  ...child,
                  to: {
                    ...child.to,
                    query: {
                      ...child.to.query,
                      filter: JSON.stringify(userPermission.permissions[0]),
                      userId:
                        userData.value.userId ||
                        userData.value.id ||
                        userData.value.user_id ||
                        null,
                    },
                  },
                };
                return updatedChild;
              }
              return null;
            })
            .filter((child) => child !== null);

          if (filteredChildren.value.length > 0) {
            // appConfig.SERVICE_COUNT=true;

            finalList.push({
              ...menu,
              children: filteredChildren.value,
            });
          }
        }
      });

      if (finalList.length > 0) {
        appConfig.FINALLIST_SERVICES = finalList;
        // console.log('appConfig.FINALLIST_SERVICES', appConfig.FINALLIST_SERVICES);
        
        return finalList.unshift({ heading: "Services" });
      } else {
        return null;
      }
    }
  }
};

condition();

// Export the final list of accessible menu
export default appConfig.user_role == "superAdmin" ? menu : finalList;

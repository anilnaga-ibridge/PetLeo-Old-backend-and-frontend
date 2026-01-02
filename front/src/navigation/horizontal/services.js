import { FindAndFetchUserPlans } from "@/apiServices/plans/api";
import appConfig from "@/services/appConfig";

const userData = ref()

const fetchUserDataWithUserPlan = async() => {
  
  try {
    const response = await FindAndFetchUserPlans(appConfig.USER_ID)

    if (response.status === 200) {
        userData.value = response.data;
    }
  } catch (error) {
    console.log(error);
    
  }
}

const getServicesFromLocal = () => {
const data = JSON.parse(localStorage.getItem("userData"));
userData.value=data.services
}


appConfig.user_role != 'superAdmin' ?  await fetchUserDataWithUserPlan() : getServicesFromLocal();

// Get role_permissions or fallback to appConfig
const userAccessiblerolesAndPermissions = userData.value.services
  ? userData.value.services
  : appConfig.userRolesAndPermissions
  ? appConfig.userRolesAndPermissions
  : [];

// Helper function to check if the user has permission to access a service
const hasPermission = (permissions) => {
  // Check if any of the permissions is true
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
    icon: { icon: "tabler-home-infinity" },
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
    icon: { icon: "tabler-building-hospital" },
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
    icon: { icon: "tabler-cut" || "tabler-scissors" },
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
    icon: { icon: "tabler-award" },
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
    icon: { icon: "tabler-walk" },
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
    icon: { icon: "tabler-home-heart" },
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
    value: "petSittersList",
    // value: 'pet_sitter_list',
    icon: { icon: "tabler-briefcase" },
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
    value: "petStoreList",
    // title: 'pet_store_list', value: '',
    icon: { icon: "tabler-briefcase" },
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
  
  if (userData.value){
    if (userData.value.user_role != "superAdmin" && userAccessiblerolesAndPermissions) {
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
                      userId: userData.value.id || userData.value.user_id || null,
                    },
                  },
                };
  
                return updatedChild;
              }
              return null;
            })
            .filter((child) => child !== null);

          if (filteredChildren.value.length > 0) {
            
            
            finalList.push({
              ...menu,
              children: filteredChildren.value,
            });
          }
        }
      });
  
      if (finalList.length > 0) {
        finalList.unshift({ heading: "Services" });
      }
    }
  }
  
};

condition();

// console.log('finalList', finalList ,);

// Export the final list of accessible menu
export default userData.value.user_role == "superAdmin" ? menu : finalList;




// import appConfig from "@/services/appConfig";

// // Get the user data from localStorage
// const userData = JSON.parse(localStorage.getItem('userData'));

// // Get role_permissions or fallback to appConfig
// const userAccessiblerolesAndPermissions = userData?.role_permissions.services || appConfig.userRolesAndPermissions.services || [];

// // Helper function to check if the user has permission to access a service
// const hasPermission = (permissions) => {
//   // Check if any of the permissions is true
//   return (
//     permissions.create === true ||
//     permissions.delete === true ||
//     permissions.edit === true ||
//     permissions.viewGlobally === true ||
//     permissions.viewOnly === true
//   );
// };

// // Filtered menu construction
// const menus = [
//   { heading: 'Services' },
//   {
//     title: 'Boarding',
//     value: 'boarding',
//     icon: { icon: 'tabler-home-infinity' },
//     children: [
//       { title: 'Boarding Bookings', value: 'boardingBookings', to: { name: 'services-Boarding-boardingBookings' }, icon: { icon: 'tabler-list' }},
//       { title: 'Boarders List', value: 'boarderList', to: { name: 'services-Boarding-boarderList' }, icon: { icon: 'tabler-briefcase' }, params: { id: 21 } },
//       { title: 'Facility List', value: 'boardingFacilityList', to: { name: 'services-Boarding-facilityList' }, icon: { icon: 'tabler-list-details' } },
//     ],
//   },
//   {
//     title: 'Veterinary',
//     value:'veterinary',
//     icon: { icon: 'tabler-building-hospital' },
//     children: [
//       { title: 'Veterinary Bookings', value: 'veterinaryBookings', to: { name: 'services-Veterinary-veterinaryBookings' }, icon: { icon: 'tabler-list' } },
//       { title: 'Veterinarian List', value: 'veterinarianList', to: { name: 'services-Veterinary-veterinarianList' }, icon: { icon: 'tabler-briefcase' }, params: { id: 21 } },
//       { title: 'Category List', value: 'vetCategoryList', to: { name: 'services-Veterinary-categoryList' }, icon: { icon: 'tabler-list' }, params: { id: 21 } },
//       { title: 'Service List', value: 'vetServiceList', to: { name: 'services-Veterinary-serviceList' }, icon: { icon: 'tabler-list-details' }, params: { id: 21 } },
//     ],
//   },
//   {
//     title: 'Grooming',
//     value: 'grooming',
//     icon: { icon: 'tabler-cut' || 'tabler-scissors' },
//     children: [
//       { title: 'Grooming Bookings', value: 'groomingBookings', to: { name: 'services-Grooming-groomingBookings' }, icon: { icon: 'tabler-list' } },
//       { title: 'Groomer List', value: 'groomerList', to: { name: 'services-Grooming-groomerList' }, icon: { icon: 'tabler-briefcase' } },
//       { title: 'Category List', value: 'groomingCategoryList', to: { name: 'services-Grooming-categoryList' }, icon: { icon: 'tabler-list' } },
//       { title: 'Service List', value: 'groomingServiceList', to: { name: 'services-Grooming-serviceList' }, icon: { icon: 'tabler-list-details' } },
//     ],
//   },
//   {
//     title: 'Training',
//     value: 'training',
//     icon: { icon: 'tabler-award' },
//     children: [
//       { title: 'Training Bookings', value: 'trainingBookings', to: { name: 'services-Training-trainingBookings' }, icon: { icon: 'tabler-list' } },
//       { title: 'Trainer List', value: 'trainerList', to: { name: 'services-Training-trainerList' }, icon: { icon: 'tabler-briefcase' } },
//       { title: 'Training Service List', value: 'trainingServiceList', to: { name: 'services-Training-trainingServiceList' }, icon: { icon: 'tabler-list-details' } },
//     ],
//   },
//   {
//     title: 'Walking',
//     value: 'walking',
//     icon: { icon: 'tabler-walk' },
//     children: [
//       { title: 'Walking Bookings', value: 'walkingBookings', to: { name: 'services-Walking-walkingBookings' }, icon: { icon: 'tabler-list' } },
//       // { title: 'Booking Request', value: 'walkerList', to: { name: 'services-Walking-bookingRequest' }, icon: { icon: 'tabler-list' } },
//       { title: 'Walker List', value: 'walkerList', to: { name: 'services-Walking-walkerList' }, icon: { icon: 'tabler-briefcase' } },
//       { title: 'Duration List', value: 'durationList', to: { name: 'services-Walking-durationList' }, icon: { icon: 'tabler-list-details' } },
//     ],
//   },
//   {
//     title: 'Daycare',
//     value: 'daycare',
//     icon: { icon: 'tabler-home-heart' },
//     children: [
//       { title: 'Daycare Bookings', value: 'daycareBookings', to: { name: 'services-Daycare-daycareBookings' }, icon: { icon: 'tabler-list' } },
//       { title: 'Day Care taker List', value: 'daycareTakerList', to: { name: 'services-Daycare-dayCareTakerList' }, icon: { icon: 'tabler-briefcase' } },
//     ],
//   },
//   {
//     title: 'Pet Sitter', value: 'petSittersList',
//     // value: 'pet_sitter_list', 
//     icon: { icon: 'tabler-briefcase' },
//     // to: { name: 'services-petSitterList' },
//     children: [
//       { title: 'Pet Sitter List', value: 'petSittersList', to: { name: 'services-petSitterList' }, icon: { icon: 'tabler-list' } },
//     ]
//   },
//   {
//     title: 'Pet Store', value: 'petStoreList',
//     // title: 'pet_store_list', value: '',
//     icon: { icon: 'tabler-briefcase' },
//     // to: { name: 'services-petStoreList' },
//     children: [
//       { title: 'Pet Store List', value: 'petStoreList', to: { name: 'services-petStoreList' }, icon: { icon: 'tabler-list' } },
//     ]
//   },
// ];

// // Create an empty list for final results
// let finalList = [
//   { heading: 'Services' },

// ];

// // Loop through the menus to check for matches with the user permissions
// menus.forEach(menu => {
//   // Only process menus that have children
//   if (menu.children) {
//     // Filter children based on user permissions
//     const filteredChildren = menu.children.filter(child => {
//       // console.log('CHILD VALUE:', child.value);
      
//       // Find the matching role/permission in userAccessiblerolesAndPermissions
//       const userPermission = userAccessiblerolesAndPermissions.find(permission => permission.value === child.value);

//       // If userPermission exists and at least one permission is true, include this child
//       return userPermission && hasPermission(userPermission.permissions[0]);
//     });

//     // If there are any accessible children, add the entire parent (menu) with filtered children to the final list
//     if (filteredChildren.length > 0) {
//       finalList.push({
//         ...menu,
//         children: filteredChildren // Replace children with the filtered list
//       });
//     }
//   }
// });

// // console.log('finalList', finalList);

// // Export the final list of accessible menus
// export default finalList;


// // // import appConfig from "@/services/appConfig";

// // // const userData = JSON.parse(localStorage.getItem('userData'));
// // // console.log('userData', userData);
// // // console.log('userData.services_data', userData.services_data);

// // // const userAccessibleServices = appConfig.accessibleServices || userData.services_data ? userData.services_data : appConfig.accessibleServices;

// // // console.log('userAccessibleServices', userAccessibleServices);

// // // const accessibleServiceNames = ref();
// // // const checkUserRole = () => {
// // //   if (userData.user_role === 'serviceProvider') {
// // //     accessibleServiceNames.value = userAccessibleServices.map(service => service.name);
// // //   } else {
// // //     accessibleServiceNames.value = []; // No filtering needed for other roles
// // //   }
// // // };

// // // // Extract service names for filtering
// // // checkUserRole();

// // // // Filter the menu dynamically based on accessible services only if the user is a service provider
// // // const filteredMenu = [
// // //   { headers:'Services' },
// // //   {
// // //     title: 'Services',
// // //     icon: { icon: 'tabler-layout-grid-add' },
// // //     children: [
// // //       {
// // //         title: 'Boarding',
// // //         value: 'boarding',
// // //         icon: { icon: 'tabler-home-infinity' },
// // //         children: [
// // //           { title: 'Boarding Bookings', value: 'boardingBookings', to: { name: 'services-Boarding-boardingBookings' }, icon: { icon: 'tabler-list' } },
// // //           { title: 'Boarders List', value: 'boarderList', to: { name: 'services-Boarding-boarderList' }, icon: { icon: 'tabler-briefcase' }, params: { id: 21 } },
// // //           { title: 'Facility List', value: 'boardingFacilityList', to: { name: 'services-Boarding-facilityList' }, icon: { icon: 'tabler-list-details' } },
// // //         ],
// // //       },
// // //       {
// // //         title: 'Veterinary',
// // //         title: 'veterinary',
// // //         icon: { icon: 'tabler-building-hospital' },
// // //         children: [
// // //           { title: 'Veterinary Bookings', value: 'veterinaryBookings', to: { name: 'services-Veterinary-veterinaryBookings' }, icon: { icon: 'tabler-list' } },
// // //           { title: 'Veterinarian List', value: 'veterinarianList', to: { name: 'services-Veterinary-veterinarianList' }, icon: { icon: 'tabler-briefcase' }, params: { id: 21 } },
// // //           { title: 'Category List', value: 'vetCategoryList', to: { name: 'services-Veterinary-categoryList' }, icon: { icon: 'tabler-list' }, params: { id: 21 } },
// // //           { title: 'Service List', value: 'vetServiceList', to: { name: 'services-Veterinary-serviceList' }, icon: { icon: 'tabler-list-details' }, params: { id: 21 } },
// // //         ],
// // //       },
// // //       {
// // //         title: 'Grooming',
// // //         value: 'grooming',
// // //         icon: { icon: 'tabler-cut' || 'tabler-scissors' },
// // //         children: [
// // //           { title: 'Grooming Bookings', value: 'groomingBookings', to: { name: 'services-Grooming-groomingBookings' }, icon: { icon: 'tabler-list' } },
// // //           { title: 'Groomer List', value: 'groomerList', to: { name: 'services-Grooming-groomerList' }, icon: { icon: 'tabler-briefcase' } },
// // //           { title: 'Category List', value: 'groomingCategoryList', to: { name: 'services-Grooming-categoryList' }, icon: { icon: 'tabler-list' } },
// // //           { title: 'Service List', value: 'groomingServiceList', to: { name: 'services-Grooming-serviceList' }, icon: { icon: 'tabler-list-details' } },
// // //         ],
// // //       },
// // //       {
// // //         title: 'Training',
// // //         value: 'training',
// // //         icon: { icon: 'tabler-award' },
// // //         children: [
// // //           { title: 'Training Bookings', value: 'trainingBookings', to: { name: 'services-Training-trainingBookings' }, icon: { icon: 'tabler-list' } },
// // //           { title: 'Trainer List', value: 'trainerList', to: { name: 'services-Training-trainerList' }, icon: { icon: 'tabler-briefcase' } },
// // //           { title: 'Training Service List', value: 'trainingServiceList', to: { name: 'services-Training-trainingServiceList' }, icon: { icon: 'tabler-list-details' } },
// // //         ],
// // //       },
// // //       {
// // //         title: 'Walking',
// // //         value: 'walking',
// // //         icon: { icon: 'tabler-walk' },
// // //         children: [
// // //           { title: 'Walking Bookings', value: 'walkingBookings', to: { name: 'services-Walking-walkingBookings' }, icon: { icon: 'tabler-list' } },
// // //           // { title: 'Booking Request', value: '', to: { name: 'services-Walking-bookingRequest' }, icon: { icon: 'tabler-list' } },
// // //           { title: 'Walker List', value: 'walkerList', to: { name: 'services-Walking-walkerList' }, icon: { icon: 'tabler-briefcase' } },
// // //           { title: 'Duration List', value: 'durationList', to: { name: 'services-Walking-durationList' }, icon: { icon: 'tabler-list-details' } },
// // //         ],
// // //       },
// // //       {
// // //         title: 'Daycare',
// // //         value: 'daycare',
// // //         icon: { icon: 'tabler-home-heart' },
// // //         children: [
// // //           { title: 'Daycare Bookings', value: 'daycareBookings', to: { name: 'services-Daycare-daycareBookings' }, icon: { icon: 'tabler-list' } },
// // //           { title: 'Day Care taker List', value: 'daycareTakerList', to: { name: 'services-Daycare-dayCareTakerList' }, icon: { icon: 'tabler-briefcase' } },
// // //         ],
// // //       },
// // //       {
// // //         title: 'Pet Sitter List',
// // //         value: 'petSittersList',
// // //         // title: 'pet_sitter_list', value: 'petSittersList',
// // //         icon: { icon: 'tabler-briefcase' },
// // //         to: { name: 'services-petSitterList' },
// // //       },
// // //       {
// // //         title: 'Pet Store List',
// // //         value: 'petStoreList',
// // //         // title: 'pet_store_list', value: 'petStoreList',
// // //         icon: { icon: 'tabler-briefcase' },
// // //         to: { name: 'services-petStoreList' },
// // //       },
// // //     ].filter(service => userData.user_role === 'serviceProvider' ? accessibleServiceNames.value.includes(service.value) : true),
// // //   },
// // // ];

// // import appConfig from "@/services/appConfig";

// // // Get the user data from localStorage
// // const userData = JSON.parse(localStorage.getItem('userData'));
// // console.log('userData', userData);

// // // Get role_permissions or fallback to appConfig
// // const userAccessiblerolesAndPermissions = appConfig.userRolesAndPermissions || userData.role_permissions || [];
// // console.log('userAccessiblerolesAndPermissions', userAccessiblerolesAndPermissions);

// // // Helper function to check if the user has permission to access a service
// // const hasPermission = (serviceValue) => {
// //   const service = userAccessiblerolesAndPermissions.find(s => s.service === serviceValue);
// //   if (service) {
// //     // Check if the user has 'viewGlobally' or 'viewOnly' permission
// //     return service.permissions.some(p => p.viewGlobally || p.viewOnly);
// //   }
// //   return false;
// // };

// // // Filtered menu construction
// // const filteredMenu = [
// //   { headers: 'Services' },
// //   {
// //     title: 'Services',
// //     icon: { icon: 'tabler-layout-grid-add' },
// //     children: [
// //       {
// //         title: 'Boarding',
// //         value: 'boarding',
// //         icon: { icon: 'tabler-home-infinity' },
// //         children: [
// //           hasPermission('boardingBookings') && {
// //             title: 'Boarding Bookings',
// //             value: 'boardingBookings',
// //             to: { name: 'services-Boarding-boardingBookings' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('boarderList') && {
// //             title: 'Boarders List',
// //             value: 'boarderList',
// //             to: { name: 'services-Boarding-boarderList' },
// //             icon: { icon: 'tabler-briefcase' },
// //           },
// //           hasPermission('boardingFacilityList') && {
// //             title: 'Facility List',
// //             value: 'boardingFacilityList',
// //             to: { name: 'services-Boarding-facilityList' },
// //             icon: { icon: 'tabler-list-details' },
// //           },
// //         ].filter(Boolean), // Filter out null/undefined values based on permissions
// //       },
// //       {
// //         title: 'Veterinary',
// //         value: 'veterinary',
// //         icon: { icon: 'tabler-building-hospital' },
// //         children: [
// //           hasPermission('veterinaryBookings') && {
// //             title: 'Veterinary Bookings',
// //             value: 'veterinaryBookings',
// //             to: { name: 'services-Veterinary-veterinaryBookings' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('veterinarianList') && {
// //             title: 'Veterinarian List',
// //             value: 'veterinarianList',
// //             to: { name: 'services-Veterinary-veterinarianList' },
// //             icon: { icon: 'tabler-briefcase' },
// //           },
// //           hasPermission('vetCategoryList') && {
// //             title: 'Category List',
// //             value: 'vetCategoryList',
// //             to: { name: 'services-Veterinary-categoryList' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('vetServiceList') && {
// //             title: 'Service List',
// //             value: 'vetServiceList',
// //             to: { name: 'services-Veterinary-serviceList' },
// //             icon: { icon: 'tabler-list-details' },
// //           },
// //         ].filter(Boolean),
// //       },
// //       {
// //         title: 'Grooming',
// //         value: 'grooming',
// //         icon: { icon: 'tabler-cut' || 'tabler-scissors' },
// //         children: [
// //           hasPermission('groomingBookings') && {
// //             title: 'Grooming Bookings',
// //             value: 'groomingBookings',
// //             to: { name: 'services-Grooming-groomingBookings' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('groomerList') && {
// //             title: 'Groomer List',
// //             value: 'groomerList',
// //             to: { name: 'services-Grooming-groomerList' },
// //             icon: { icon: 'tabler-briefcase' },
// //           },
// //           hasPermission('groomingCategoryList') && {
// //             title: 'Category List',
// //             value: 'groomingCategoryList',
// //             to: { name: 'services-Grooming-categoryList' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('groomingServiceList') && {
// //             title: 'Service List',
// //             value: 'groomingServiceList',
// //             to: { name: 'services-Grooming-serviceList' },
// //             icon: { icon: 'tabler-list-details' },
// //           },
// //         ].filter(Boolean),
// //       },
// //       {
// //         title: 'Training',
// //         value: 'training',
// //         icon: { icon: 'tabler-award' },
// //         children: [
// //           hasPermission('trainingBookings') && {
// //             title: 'Training Bookings',
// //             value: 'trainingBookings',
// //             to: { name: 'services-Training-trainingBookings' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('trainerList') && {
// //             title: 'Trainer List',
// //             value: 'trainerList',
// //             to: { name: 'services-Training-trainerList' },
// //             icon: { icon: 'tabler-briefcase' },
// //           },
// //           hasPermission('trainingServiceList') && {
// //             title: 'Training Service List',
// //             value: 'trainingServiceList',
// //             to: { name: 'services-Training-trainingServiceList' },
// //             icon: { icon: 'tabler-list-details' },
// //           },
// //         ].filter(Boolean),
// //       },
// //       {
// //         title: 'Walking',
// //         value: 'walking',
// //         icon: { icon: 'tabler-walk' },
// //         children: [
// //           hasPermission('walkingBookings') && {
// //             title: 'Walking Bookings',
// //             value: 'walkingBookings',
// //             to: { name: 'services-Walking-walkingBookings' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('walkerList') && {
// //             title: 'Walker List',
// //             value: 'walkerList',
// //             to: { name: 'services-Walking-walkerList' },
// //             icon: { icon: 'tabler-briefcase' },
// //           },
// //           hasPermission('durationList') && {
// //             title: 'Duration List',
// //             value: 'durationList',
// //             to: { name: 'services-Walking-durationList' },
// //             icon: { icon: 'tabler-list-details' },
// //           },
// //         ].filter(Boolean),
// //       },
// //       {
// //         title: 'Daycare',
// //         value: 'daycare',
// //         icon: { icon: 'tabler-home-heart' },
// //         children: [
// //           hasPermission('daycareBookings') && {
// //             title: 'Daycare Bookings',
// //             value: 'daycareBookings',
// //             to: { name: 'services-Daycare-daycareBookings' },
// //             icon: { icon: 'tabler-list' },
// //           },
// //           hasPermission('daycareTakerList') && {
// //             title: 'Day Care Taker List',
// //             value: 'daycareTakerList',
// //             to: { name: 'services-Daycare-dayCareTakerList' },
// //             icon: { icon: 'tabler-briefcase' },
// //           },
// //         ].filter(Boolean),
// //       },
// //       {
// //         title: 'Pet Sitter List',
// //         value: 'petSittersList',
// //         icon: { icon: 'tabler-briefcase' },
// //         to: { name: 'services-petSitterList' },
// //         // Only show if the user has permission for petSittersList
// //         visible: hasPermission('petSittersList'),
// //       },
// //       {
// //         title: 'Pet Store List',
// //         value: 'petStoreList',
// //         icon: { icon: 'tabler-briefcase' },
// //         to: { name: 'services-petStoreList' },
// //         visible: hasPermission('petStoreList'),
// //       },
// //     ].filter(service => service.visible !== false), // Remove services that are not visible based on permissions
// //   },
// // ];

// // // Export the filtered menu
// // export default filteredMenu;

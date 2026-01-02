// appConfig.js
let userData = JSON.parse(localStorage.getItem("userData") || "{}");

const updateAppConfig = () => {
  userData = JSON.parse(localStorage.getItem("userData") || "{}");
  appConfig.user_role =
    userData && userData.user_role ? userData.user_role : null;
  appConfig.USER_ID = userData.id
    ? userData.id
    : userData.user_id
    ? userData.user_id
    : null;
  appConfig.USER_EMAIL = userData.email ? userData.email : null;
  appConfig.userRolesAndPermissions = userData.currentPlan_data
    ? userData.currentPlan_data.services
    : null;
  appConfig.SERVICE_COUNT =
    userData && userData.services && userData.services.length > 0;
  appConfig.is_allFields_verified =
    userData && userData.is_allFields_verified
      ? userData.is_allFields_verified
      : null;
};

const getUserId = () => {
  let userData = JSON.parse(localStorage.getItem("userData") || "{}");

  //subuser
  if (userData.user_role === "subuser") {
    return userData.user;
  }

  //admin
  if (userData.user_role === "company" || userData.user_role === "individual") {
    return userData.id
      ? userData.id
      : userData.user_id
      ? userData.user_id
      : null;
  }

  //super-admin
  if (userData.user_role === "superAdmin") {
    return userData.id
      ? userData.id
      : userData.user_id
      ? userData.user_id
      : null;
  }
};

const getSubUserId = () => {
  let userData = JSON.parse(localStorage.getItem("userData") || "{}");
  if (userData.user_role === "subuser") {
    return userData.id;
  }
};

const appConfig = {
  user_role: userData && userData.user_role ? userData.user_role : null,
  USER_ID: getUserId(),
  SUBUSER_ID: getSubUserId(),

  // USER_ID: userData.id ? userData.id : userData.user_id ? userData.user_id : null,
  USER_EMAIL: userData.email ? userData.email : null,
  userRolesAndPermissions: userData.currentPlan_data
    ? userData.currentPlan_data.services
    : null,
  SERVICE_COUNT: userData && userData.services && userData.services.length > 0,
  is_allFields_verified:
    userData && userData.is_allFields_verified
      ? userData.is_allFields_verified
      : null,
  plan_id: userData && userData.currentPlan ? userData.currentPlan : null,
  FINALLIST_SERVICES: [],
  role_id: userData.roles_permissions,

  updateAppConfig,
};

export default appConfig;

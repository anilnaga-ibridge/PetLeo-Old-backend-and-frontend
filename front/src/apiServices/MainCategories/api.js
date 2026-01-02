import appConfig from "@/services/appConfig";
import axios from "axios";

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


export const fetchAllCategoriesGlobal = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/SuperAdmin/service/category/fetchAll/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllServiceFacilitiesGlobal = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/SuperAdmin/service/facility/fetchAll/`,
      data,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllCategoriesByServicesGlobal = async (
  serviceName,
  userId
) => {
  try {
    const response = await axios.post(
      `/api/auth/CategoriesForServices/services/fetchCategories/byServices/`,
      {
        serviceName,
      },
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

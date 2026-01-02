import axios from "@axios";
import appConfig from "@/services/appConfig";

export const FetchDynamicMenu = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/dynamic/services/fetchAll/`
    );
    return response;
  } catch (error) {
    return error;
  }
};